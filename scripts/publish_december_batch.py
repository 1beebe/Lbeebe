"""Publish the two approved posts without an AI run or extra credentials."""
import datetime as dt
import os
from pathlib import Path
import re
import subprocess
from zoneinfo import ZoneInfo

SOURCE = "3979eb32b646319ba3b1a6b8e0438d937a159e3f"
POSTS = [
    ("2026-12-16", "should-a-small-business-train-the-team-first-or-set-up-ai-tools-first"),
    ("2026-12-18", "should-a-small-business-build-an-ai-agent-or-set-up-shared-skills"),
]

def git(*args):
    return subprocess.check_output(["git", *args], text=True)

def source(path):
    return git("show", f"{SOURCE}:{path}")

def publish(slug, date):
    directory = f"blog/{slug}"
    if Path(f"{directory}/index.html").exists():
        print(f"Already published: {slug}")
        return
    card = next(b for b in re.findall(r"      <li>[\s\S]*?      </li>", source("blog/index.html")) if f'href="/blog/{slug}/"' in b)
    listing = Path("blog/index.html")
    current = listing.read_text()
    marker = '<ul class="post-list">'
    assert current.count(marker) == 1
    current = current.replace(marker, marker + "\n" + card, 1)
    llms = Path("llms.txt")
    line = next(l for l in source("llms.txt").splitlines() if f"https://lbeebe.com/blog/{slug}/" in l)
    llms_current = llms.read_text()
    marker_llms = "- [Editorial standards](https://lbeebe.com/editorial-standards/):"
    assert llms_current.count(marker_llms) == 1
    llms_current = llms_current.replace(marker_llms, line + "\n" + marker_llms, 1)
    sitemap = Path("sitemap.xml")
    sitemap_current = sitemap.read_text()
    url = next(b for b in re.findall(r"  <url>[\s\S]*?  </url>", source("sitemap.xml")) if f"https://lbeebe.com/blog/{slug}/" in b)
    assert sitemap_current.count("</urlset>") == 1
    sitemap_current = sitemap_current.replace("</urlset>", url + "\n</urlset>", 1)
    subprocess.run(["git", "checkout", SOURCE, "--", directory], check=True)
    listing.write_text(current)
    llms.write_text(llms_current)
    sitemap.write_text(sitemap_current)
    print(f"Prepared {date}: {slug}")

def main():
    now = dt.datetime.now(ZoneInfo("America/New_York"))
    # Catch up delayed runs, but never publish before 9 AM Eastern.
    if now.year != 2026 or now.month != 12:
        print("This batch is only authorized for December 2026.")
        return
    subprocess.run(["git", "fetch", "origin", "batch-2026-12-14"], check=True)
    for date, slug in POSTS:
        if now >= dt.datetime.fromisoformat(date + "T09:00:00").replace(tzinfo=ZoneInfo("America/New_York")):
            publish(slug, date)
    subprocess.run(["git", "add", "blog", "llms.txt", "sitemap.xml"], check=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode == 0:
        print("Nothing due or all due posts already published.")
    elif os.environ.get("DRY_RUN") == "1":
        print("Dry run: changes staged, no commit or push.")
    else:
        subprocess.run(["git", "config", "user.name", "github-actions[bot]"], check=True)
        subprocess.run(["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"], check=True)
        subprocess.run(["git", "commit", "-m", "Publish approved December blog post"], check=True)
        subprocess.run(["git", "push", "origin", "HEAD:main"], check=True)

if __name__ == "__main__":
    main()
