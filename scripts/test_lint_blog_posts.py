#!/usr/bin/env python3
"""Self-check for scripts/lint_blog_posts.py. Stdlib only."""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
LINTER = REPO_ROOT / "scripts" / "lint_blog_posts.py"

GOOD_POST = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Good draft</title>
<meta name="author" content="Ligaya Beebe">
<link rel="canonical" href="https://lbeebe.com/blog/good-draft/">
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"BlogPosting","headline":"Good draft","author":{"@type":"Person","name":"Ligaya Beebe"}}
</script>
</head>
<body>
<p class="byline">By Ligaya Beebe · <time datetime="2026-12-21">December 21, 2026</time></p>
<figure><img src="og.png" alt="Good draft card"></figure>
<p>A short post with a plain hyphen - and an en dash for a range, 2026–2027.</p>
<p><a href="https://calendly.com/ligaya-b/chat?utm_source=lbeebe.com&amp;utm_medium=website&amp;utm_campaign=good-draft&amp;utm_content=post-cta">Book a call</a></p>
<section class="sources"><h2>Sources</h2><ol><li><a href="https://example.com">Example source</a></li></ol></section>
</body>
</html>
"""

BAD_POST = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Bad draft</title>
<meta name="author" content="Ligaya Beebe">
<link rel="canonical" href="https://lbeebe.com/blog/bad-draft/">
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"BlogPosting","headline":"Bad draft","author":{"@type":"Person","name":"Ligaya Beebe"}}
</script>
</head>
<body>
<p class="byline">By Ligaya Beebe · <time datetime="2026-12-21">December 21, 2026</time></p>
<figure><img src="og.png" alt=""></figure>
<p>This sentence uses an em dash — right here, plus &mdash; and &#8212;.</p>
<p>This draft talks about AI enablement and a culture of curiosity.</p>
<p><a href="https://calendly.com/ligaya-b/chat">Book a call</a></p>
</body>
</html>
"""


def run_linter(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(LINTER), *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
    )


def assert_true(condition: bool, message: str) -> None:
    if not condition:
        raise SystemExit(message)


def main() -> int:
    all_result = run_linter(["--all"])
    assert_true(
        all_result.returncode == 0,
        "Existing posts should pass --all:\n"
        + all_result.stdout
        + all_result.stderr,
    )

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        good_dir = tmp_path / "good-draft"
        bad_dir = tmp_path / "bad-draft"
        good_dir.mkdir()
        bad_dir.mkdir()
        good_file = good_dir / "index.html"
        bad_file = bad_dir / "index.html"
        good_file.write_text(GOOD_POST, encoding="utf-8")
        bad_file.write_text(BAD_POST, encoding="utf-8")

        good_result = run_linter([str(good_file)])
        assert_true(
            good_result.returncode == 0,
            "Synthetic good draft should pass:\n"
            + good_result.stdout
            + good_result.stderr,
        )

        bad_result = run_linter([str(bad_file)])
        output = bad_result.stdout + bad_result.stderr
        assert_true(bad_result.returncode != 0, "Synthetic bad draft should fail")
        for needle in (
            "em dash in prose",
            "Calendly link is missing UTM parameters",
            "banned term or AI-slop phrase: AI enablement",
            "banned term or AI-slop phrase: culture of curiosity",
            "<img> has empty alt text",
            "missing Sources section",
        ):
            assert_true(needle in output, f"Bad draft output missing {needle!r}:\n{output}")

        encoded = bad_dir / "encoded.html"
        encoded.write_text(
            GOOD_POST.replace("plain hyphen -", "encoded dash \\u2014 here"),
            encoding="utf-8",
        )
        encoded_result = run_linter([str(encoded)])
        encoded_output = encoded_result.stdout + encoded_result.stderr
        assert_true(encoded_result.returncode != 0, "Encoded em dash should fail")
        assert_true(
            "\\u2014" in encoded_output,
            f"Encoded em dash not reported:\n{encoded_output}",
        )

    print("OK: lint_blog_posts self-check passed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
