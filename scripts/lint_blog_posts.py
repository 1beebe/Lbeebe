#!/usr/bin/env python3
"""Lint lbeebe.com blog posts for house style, tracking, and structure.

Uses only the Python standard library. Typical usage:

    python3 scripts/lint_blog_posts.py --all
    python3 scripts/lint_blog_posts.py --changed
    python3 scripts/lint_blog_posts.py blog/what-is-an-ai-agent/index.html
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlparse

REPO_ROOT = Path(__file__).resolve().parent.parent
BLOG_DIR = REPO_ROOT / "blog"
POST_PATH_RE = re.compile(r"(?:^|/)blog/([^/]+)/index\.html$")

# Three posts published before the Sources heading became standard. They cite
# sources inline and in JSON-LD. Every other current post has the heading, and
# new posts are expected to include it.
LEGACY_POSTS_WITHOUT_SOURCES = frozenset(
    {
        "how-should-a-10-person-company-start-using-ai-agents",
        "how-to-tell-if-anyone-is-using-chatgpt-licenses",
        "what-is-an-ai-agent",
    }
)

CALENDLY_PATH = "calendly.com/ligaya-b/chat"
REQUIRED_UTM = {
    "utm_source": "lbeebe.com",
    "utm_medium": "website",
}
REQUIRED_UTM_NONEMPTY = ("utm_campaign", "utm_content")

# Same terms Answer Desk grepped for in the ad-hoc batch check.
BANNED_PATTERNS = (
    (re.compile(r"AI enablement", re.I), "AI enablement"),
    (re.compile(r"culture of curiosity", re.I), "culture of curiosity"),
    (re.compile(r"\bCAS\b", re.I), "CAS"),
    (re.compile(r"\bJae\b", re.I), "Jae"),
    (re.compile(r"Yong", re.I), "Yong"),
)

EM_DASH_FORMS = (
    ("\u2014", "U+2014"),
    ("&mdash;", "&mdash;"),
    ("&#8212;", "&#8212;"),
    ("&#x2014;", "&#x2014;"),
    ("&#X2014;", "&#X2014;"),
    ("\\u2014", "\\u2014"),
)

STYLE_OR_COMMENT_RE = re.compile(
    r"<style\b[^>]*>.*?</style>|<!--.*?-->",
    re.I | re.S,
)
JSON_LD_RE = re.compile(
    r'<script\b[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
    re.I | re.S,
)
CALENDLY_RE = re.compile(
    r"https?://(?:www\.)?calendly\.com/ligaya-b/chat[^\s\"'<>]*",
    re.I,
)
BYLINE_RE = re.compile(
    r'class=["\']byline["\'][^>]*>.*?Ligaya Beebe',
    re.I | re.S,
)
SOURCES_HEADING_RE = re.compile(
    r"<h2\b[^>]*>\s*Sources\s*</h2>",
    re.I,
)
AUTHOR_META_RE = re.compile(
    r'<meta\b[^>]*name=["\']author["\'][^>]*content=["\']Ligaya Beebe["\']'
    r'|<meta\b[^>]*content=["\']Ligaya Beebe["\'][^>]*name=["\']author["\']',
    re.I,
)


class Finding:
    __slots__ = ("path", "line", "message")

    def __init__(self, path: Path, line: int, message: str) -> None:
        self.path = path
        self.line = line
        self.message = message

    def format(self) -> str:
        rel = display_path(self.path)
        return f"{rel}:{self.line}: {self.message}"


def display_path(path: Path) -> str:
    try:
        return str(path.resolve().relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def mask_non_prose(text: str) -> str:
    """Blank CSS and comments while keeping line breaks so numbers stay stable."""

    def repl(match: re.Match[str]) -> str:
        return re.sub(r"[^\n]", " ", match.group(0))

    return STYLE_OR_COMMENT_RE.sub(repl, text)


def line_of(text: str, index: int) -> int:
    return text.count("\n", 0, index) + 1


def slug_for(path: Path, text: str) -> str | None:
    resolved = path.resolve()
    match = POST_PATH_RE.search(str(resolved).replace("\\", "/"))
    if match:
        return match.group(1)
    canonical = re.search(
        r'<link\b[^>]*rel=["\']canonical["\'][^>]*href=["\']https://lbeebe\.com/blog/([^/"\']+)/["\']',
        text,
        re.I,
    )
    if canonical:
        return canonical.group(1)
    if path.name == "index.html" and path.parent.name not in {"", ".", "blog"}:
        return path.parent.name
    return None


def is_blog_post_path(path: Path) -> bool:
    posix = str(path).replace("\\", "/")
    return bool(POST_PATH_RE.search(posix)) and not posix.endswith("blog/index.html")


def iter_all_posts() -> list[Path]:
    if not BLOG_DIR.is_dir():
        return []
    return sorted(
        p for p in BLOG_DIR.glob("*/index.html") if p.parent.name != "blog"
    )


def git_output(args: list[str]) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=REPO_ROOT,
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"git {' '.join(args)} failed")
    return result.stdout


def resolve_base_ref(explicit: str | None) -> str:
    if explicit:
        return explicit
    env_base = os.environ.get("LINT_BASE_REF") or os.environ.get("GITHUB_BASE_REF")
    if env_base:
        if env_base.startswith("origin/") or re.fullmatch(r"[0-9a-f]{7,40}", env_base):
            return env_base
        return f"origin/{env_base}"
    for candidate in ("origin/main", "main"):
        probe = subprocess.run(
            ["git", "rev-parse", "--verify", candidate],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
        )
        if probe.returncode == 0:
            return candidate
    raise RuntimeError("Could not determine a base ref for --changed")


def changed_post_paths(base: str) -> list[Path]:
    names: set[str] = set()
    diff_cmds = [
        ["diff", "--name-only", "--diff-filter=ACMR", f"{base}...HEAD"],
        ["diff", "--name-only", "--diff-filter=ACMR", base],
        ["diff", "--name-only", "--diff-filter=ACMR", "--cached"],
        ["ls-files", "--others", "--exclude-standard"],
    ]
    for cmd in diff_cmds:
        try:
            output = git_output(cmd)
        except RuntimeError:
            if cmd[0] == "diff" and cmd[-1] == f"{base}...HEAD":
                output = git_output(["diff", "--name-only", "--diff-filter=ACMR", base])
            else:
                raise
        for line in output.splitlines():
            line = line.strip()
            if line:
                names.add(line)

    posts = []
    for name in sorted(names):
        path = REPO_ROOT / name
        if is_blog_post_path(path) and path.is_file():
            posts.append(path)
    return posts


class ImgAltParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.images: list[tuple[int, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "img":
            return
        attr_map = {name.lower(): value for name, value in attrs}
        alt = attr_map["alt"] if "alt" in attr_map else None
        self.images.append((self.getpos()[0], alt))


def parse_utm(url: str) -> dict[str, list[str]]:
    decoded = html.unescape(url)
    parsed = urlparse(decoded)
    return parse_qs(parsed.query, keep_blank_values=True)


def check_em_dashes(path: Path, text: str) -> list[Finding]:
    findings: list[Finding] = []
    prose = mask_non_prose(text)
    lowered = prose.lower()
    for form, label in EM_DASH_FORMS:
        haystack = lowered if form.startswith("&") or form.startswith("&#") else prose
        needle = form.lower() if haystack is lowered else form
        start = 0
        while True:
            index = haystack.find(needle, start)
            if index == -1:
                break
            findings.append(
                Finding(path, line_of(prose, index), f"em dash in prose ({label})")
            )
            start = index + len(needle)
    return findings


def check_banned_terms(path: Path, text: str) -> list[Finding]:
    findings: list[Finding] = []
    for line_no, line in enumerate(text.splitlines(), 1):
        for pattern, label in BANNED_PATTERNS:
            if pattern.search(line):
                findings.append(
                    Finding(path, line_no, f"banned term or AI-slop phrase: {label}")
                )
    return findings


def check_utm(path: Path, text: str, slug: str | None) -> list[Finding]:
    findings: list[Finding] = []
    matches = list(CALENDLY_RE.finditer(text))
    if not matches:
        findings.append(
            Finding(
                path,
                1,
                f"missing Calendly link to {CALENDLY_PATH}",
            )
        )
        return findings

    for match in matches:
        url = match.group(0).rstrip(").,;")
        line = line_of(text, match.start())
        params = parse_utm(url)
        if not params:
            findings.append(
                Finding(
                    path,
                    line,
                    "Calendly link is missing UTM parameters "
                    "(need utm_source, utm_medium, utm_campaign, utm_content)",
                )
            )
            continue
        for key, expected in REQUIRED_UTM.items():
            values = params.get(key, [])
            if not values or values[0] != expected:
                got = values[0] if values else "missing"
                findings.append(
                    Finding(
                        path,
                        line,
                        f"Calendly link {key} should be {expected!r}, got {got!r}",
                    )
                )
        for key in REQUIRED_UTM_NONEMPTY:
            values = params.get(key, [])
            if not values or not values[0].strip():
                findings.append(
                    Finding(path, line, f"Calendly link is missing {key}")
                )
        campaign = (params.get("utm_campaign") or [""])[0]
        if slug and campaign and campaign != slug:
            findings.append(
                Finding(
                    path,
                    line,
                    f"Calendly utm_campaign should match the post slug {slug!r}, "
                    f"got {campaign!r}",
                )
            )
    return findings


def check_images(path: Path, text: str) -> list[Finding]:
    parser = ImgAltParser()
    parser.feed(text)
    findings: list[Finding] = []
    if not parser.images:
        findings.append(Finding(path, 1, "post has no <img> tags"))
        return findings
    for line, alt in parser.images:
        if alt is None:
            findings.append(Finding(path, line, "<img> is missing an alt attribute"))
        elif not alt.strip():
            findings.append(Finding(path, line, "<img> has empty alt text"))
    return findings


def load_json_ld(text: str) -> list[tuple[int, object | None, str | None]]:
    blocks: list[tuple[int, object | None, str | None]] = []
    for match in JSON_LD_RE.finditer(text):
        raw = match.group(1).strip()
        line = line_of(text, match.start())
        try:
            blocks.append((line, json.loads(raw), None))
        except json.JSONDecodeError as exc:
            blocks.append((line, None, str(exc)))
    return blocks


def blog_posting_nodes(data: object) -> list[dict]:
    nodes: list[dict] = []
    if isinstance(data, dict):
        graph = data.get("@graph")
        if isinstance(graph, list):
            for item in graph:
                if isinstance(item, dict) and item.get("@type") == "BlogPosting":
                    nodes.append(item)
        elif data.get("@type") == "BlogPosting":
            nodes.append(data)
    elif isinstance(data, list):
        for item in data:
            nodes.extend(blog_posting_nodes(item))
    return nodes


def check_structure(path: Path, text: str, slug: str | None) -> list[Finding]:
    findings: list[Finding] = []

    if not AUTHOR_META_RE.search(text):
        findings.append(
            Finding(path, 1, 'missing <meta name="author" content="Ligaya Beebe">')
        )

    byline = BYLINE_RE.search(text)
    if not byline:
        findings.append(
            Finding(path, 1, "missing author byline for Ligaya Beebe")
        )

    json_ld_blocks = load_json_ld(text)
    if not json_ld_blocks:
        findings.append(Finding(path, 1, "missing JSON-LD structured data"))
    else:
        postings: list[dict] = []
        for line, data, error in json_ld_blocks:
            if error:
                findings.append(Finding(path, line, f"JSON-LD is not valid JSON: {error}"))
                continue
            postings.extend(blog_posting_nodes(data))
        if json_ld_blocks and not postings and not any(err for _, _, err in json_ld_blocks):
            findings.append(
                Finding(path, json_ld_blocks[0][0], "JSON-LD is missing a BlogPosting node")
            )
        for posting in postings:
            author = posting.get("author")
            name = None
            if isinstance(author, dict):
                name = author.get("name")
            elif isinstance(author, str):
                name = author
            if name != "Ligaya Beebe":
                line = json_ld_blocks[0][0]
                findings.append(
                    Finding(
                        path,
                        line,
                        "JSON-LD BlogPosting author should be Ligaya Beebe",
                    )
                )

    has_sources = bool(SOURCES_HEADING_RE.search(text))
    if has_sources:
        sources_line = line_of(text, SOURCES_HEADING_RE.search(text).start())
        after = text[SOURCES_HEADING_RE.search(text).end() :]
        section = after.split("</section>", 1)[0]
        if not re.search(r"<li\b", section, re.I):
            findings.append(
                Finding(path, sources_line, "Sources section has no list items")
            )
    elif slug not in LEGACY_POSTS_WITHOUT_SOURCES:
        findings.append(Finding(path, 1, "missing Sources section"))

    return findings


def lint_file(path: Path) -> list[Finding]:
    text = path.read_text(encoding="utf-8")
    slug = slug_for(path, text)
    findings: list[Finding] = []
    findings.extend(check_em_dashes(path, text))
    findings.extend(check_banned_terms(path, text))
    findings.extend(check_utm(path, text, slug))
    findings.extend(check_images(path, text))
    findings.extend(check_structure(path, text, slug))
    findings.sort(key=lambda item: (str(item.path), item.line, item.message))
    return findings


def collect_paths(args: argparse.Namespace) -> list[Path]:
    modes = sum(bool(x) for x in (args.all, args.changed, args.paths))
    if modes != 1:
        raise RuntimeError("Specify exactly one of: file paths, --changed, or --all")

    if args.all:
        posts = iter_all_posts()
        if not posts:
            raise RuntimeError(f"No blog posts found under {BLOG_DIR}")
        return posts

    if args.changed:
        return changed_post_paths(resolve_base_ref(args.base))

    paths: list[Path] = []
    for raw in args.paths:
        path = Path(raw)
        if not path.is_absolute():
            path = (Path.cwd() / path).resolve()
        if path.is_dir():
            candidate = path / "index.html"
            if not candidate.is_file():
                raise RuntimeError(f"No index.html in directory {path}")
            path = candidate
        if not path.is_file():
            raise RuntimeError(f"File not found: {raw}")
        paths.append(path)
    return paths


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Lint lbeebe.com blog posts for style, UTM tags, and structure."
    )
    parser.add_argument("paths", nargs="*", help="Blog post HTML files or post directories")
    parser.add_argument(
        "--all",
        action="store_true",
        help="Lint every blog post under blog/<slug>/index.html",
    )
    parser.add_argument(
        "--changed",
        action="store_true",
        help="Lint blog posts changed vs the base ref (default: origin/main)",
    )
    parser.add_argument(
        "--base",
        help="Base ref for --changed (branch, origin/branch, or commit SHA)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        paths = collect_paths(args)
    except RuntimeError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2

    if args.changed and not paths:
        print("No changed blog posts to lint.")
        return 0

    findings: list[Finding] = []
    for path in paths:
        findings.extend(lint_file(path))

    for finding in findings:
        print(finding.format())

    file_count = len(paths)
    if findings:
        print(
            f"{len(findings)} violation(s) in {file_count} file(s).",
            file=sys.stderr,
        )
        return 1

    print(f"OK: {file_count} blog post(s) passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
