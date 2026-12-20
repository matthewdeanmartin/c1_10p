"""Can a bot use this site with simple tools? Standard library only.

bot_check.py public     check a build the way a bot reads it: raw HTML, no JavaScript, no CSS
bot_check.py --live     fetch the published site with curl, as several kinds of bot
"""

import json
import subprocess
import sys
import tomllib
import urllib.robotparser
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from xml.etree import ElementTree

BASE = tomllib.loads((Path(__file__).resolve().parent.parent / "hugo.toml").read_text(encoding="utf-8"))["baseURL"]
BOTS = ["curl/8.0", "Wget/1.21", "python-requests/2.32", "GPTBot/1.2", "ClaudeBot/1.0", "Googlebot/2.1"]
FOR_BOTS = ["llms.txt", "robots.txt", "humans.txt", "sitemap.xml", "foaf.rdf", "mastodon.opml"]
VOID = set("area base br col embed hr img input link meta source track wbr".split())

# Fetch tools often cut long pages short, and scripts are extras here.
MAX_PAGE, MAX_LLMS, MAX_SCRIPTS = 60_000, 40_000, 30_000
MIN_TEXT = 60


class Page(HTMLParser):
    """What's left of a page without a browser."""

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.open, self.problems, self.links, self.assets, self.data = [], [], [], [], []
        self.seen, self.title, self.main, self.hidden = [], "", "", ""
        self.description = self.lang = None
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, pairs):
        attrs = dict(pairs)
        self.seen.append(tag)
        is_hidden = "hidden" in attrs or "display:none" in (attrs.get("style") or "").replace(" ", "")
        if tag not in VOID:
            self.open.append((tag, is_hidden, attrs))
        if tag == "html":
            self.lang = attrs.get("lang")
        if tag == "meta" and attrs.get("name") == "description":
            self.description = attrs.get("content")
        if tag == "meta" and attrs.get("name") == "robots" and "no" in (attrs.get("content") or ""):
            self.problems.append("tells bots to stay away")
        if tag == "meta" and (attrs.get("http-equiv") or "").lower() == "refresh":
            self.problems.append("redirects with a meta refresh")
        if tag == "a":
            href = attrs.get("href") or ""
            if not href or href == "#" or href.startswith("javascript:"):
                self.problems.append("has a link that goes nowhere without JavaScript")
            self.links.append(href)
        if tag == "img" and "alt" not in attrs:
            self.problems.append("has an image without alt")
        if tag in {"img", "script"} and attrs.get("src"):
            self.assets.append(attrs["src"])
        if tag == "link" and attrs.get("href"):
            self.assets.append(attrs["href"])
        if tag in {"button", "form"} and not any(h for _, h, _ in self.open):
            self.problems.append(f"shows a {tag} that does nothing without JavaScript")
        if any(name.startswith("on") for name in attrs):
            self.problems.append("has an inline event handler")

    def handle_endtag(self, tag):
        for i in range(len(self.open) - 1, -1, -1):
            if self.open[i][0] == tag:
                del self.open[i:]
                break

    def handle_data(self, text):
        tags = [tag for tag, _, _ in self.open]
        if "script" in tags:
            self.data.append((self.open[-1][2].get("type"), text))
        elif "style" in tags:
            pass
        elif "title" in tags and "svg" not in tags:
            self.title += text
        elif any(h for _, h, _ in self.open):
            self.hidden += text
        elif "main" in tags:
            if text.strip() and "h1" not in self.seen:
                self.problems.append("has text before its h1, so readers meet it before they know what the page is")
            self.main += text


def local_file(site, url):
    """The built file behind a URL on this site, or None for other sites."""
    if not url.startswith(BASE):
        return None
    path = urlsplit(url).path.removeprefix(urlsplit(BASE).path)
    return site / (path + "index.html" if not path or path.endswith("/") else path)


def check_build(site):
    problems, pages = [], {}
    for file in sorted(site.rglob("*.html")):
        name = file.relative_to(site).as_posix()
        raw = file.read_bytes()
        page = Page(raw.decode("utf-8"))
        url = BASE + name.removesuffix("index.html")
        pages[url] = page
        found = list(page.problems)
        if not page.title.strip() or not page.description or not page.lang:
            found.append("needs a title, a description and a language")
        if page.seen.count("h1") != 1 or page.seen.count("main") != 1:
            found.append("needs exactly one h1 and one main")
        if name != "404.html" and len(" ".join(page.main.split())) < MIN_TEXT:
            found.append("has almost no text without JavaScript")
        if page.hidden.strip():
            found.append(f"has hidden text that bots will read as real: {' '.join(page.hidden.split())[:80]!a}")
        if len(raw) > MAX_PAGE:
            found.append(f"is {len(raw):,} bytes, over {MAX_PAGE:,}")
        for kind, text in page.data:
            if kind != "application/ld+json":
                found.append("has an inline script")
                continue
            try:
                json.loads(text)
            except ValueError:
                found.append("has JSON-LD that doesn't parse")
        for link in page.links + page.assets:
            target = local_file(site, urljoin(url, link).split("#")[0].split("?")[0])
            if target and not target.is_file():
                found.append(f"links to a missing page or file: {link}")
        problems += [f"{name}: {p}" for p in dict.fromkeys(found)]

    missing = [name for name in [*FOR_BOTS, "profile.json", "llms-full.txt"] if not (site / name).is_file()]
    if missing or BASE not in pages:
        return [*problems, f"missing: {', '.join(missing) or 'index.html'}"]
    for name in FOR_BOTS:
        if name.endswith((".xml", ".rdf", ".opml")):
            try:
                ElementTree.parse(site / name)
            except ElementTree.ParseError:
                problems.append(f"{name}: doesn't parse")

    # Follow links from the home page, as a crawler would.
    reached, queue = set(), [BASE]
    while queue:
        url = queue.pop()
        if url in pages and url not in reached:
            reached.add(url)
            queue += [urljoin(url, link).split("#")[0] for link in pages[url].links]
    llms = (site / "llms.txt").read_text(encoding="utf-8")
    try:
        locations = {loc.text or "" for loc in ElementTree.parse(site / "sitemap.xml").iter(
            "{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
    except ElementTree.ParseError:
        return problems
    full = (site / "llms-full.txt").read_text(encoding="utf-8")
    full_urls = set(full.splitlines())
    try:
        profile = json.loads((site / "profile.json").read_text(encoding="utf-8"))
        if not isinstance(profile, dict) or profile.get("@type") != "ProfilePage" or profile.get("url") != BASE:
            problems.append("profile.json: expected a ProfilePage for this site")
    except ValueError:
        problems.append("profile.json: invalid JSON")
    excluded = {BASE + "404.html", BASE + "good-spiders-spin-silk/"}
    for url in sorted(pages.keys() - excluded - locations):
        problems.append(f"sitemap.xml: missing public page: {url}")
    for url in sorted(locations & excluded):
        problems.append(f"sitemap.xml: unexpected page: {url}")
    for url in sorted(locations):
        if url not in pages:
            problems.append(f"sitemap.xml: lists a missing page: {url}")
        elif url not in reached:
            problems.append(f"{url}: can't be reached by following links from the home page")
        if url not in full_urls:
            problems.append(f"llms-full.txt: missing page: {url}")
        if url not in llms:
            problems.append(f"llms.txt: doesn't mention {url}")
    if BASE + "llms.txt" not in {urljoin(BASE, link) for link in pages[BASE].links}:
        problems.append("index.html: needs a visible link to llms.txt")
    if not llms.startswith("# ") or len(llms.encode()) > MAX_LLMS:
        problems.append(f"llms.txt: should start with a # heading and stay under {MAX_LLMS:,} bytes")
    robots = urllib.robotparser.RobotFileParser()
    robots.parse((site / "robots.txt").read_text(encoding="utf-8").splitlines())
    problems += [f"robots.txt: turns away {bot}" for bot in BOTS if not robots.can_fetch(bot, BASE)]
    scripts = sum(file.stat().st_size for file in site.rglob("*.js"))
    if scripts > MAX_SCRIPTS:
        problems.append(f"scripts add up to {scripts:,} bytes, over {MAX_SCRIPTS:,}")
    return problems


def curl(url, bot):
    command = ["curl", "--silent", "--max-time", "20", "--user-agent", bot, "--write-out", "\n%{http_code} %{content_type}", url]
    body, _, info = subprocess.run(command, capture_output=True).stdout.decode("utf-8", "replace").rpartition("\n")
    return body, info


def check_live():
    """One small request at a time. Good bots don't hammer the server."""
    problems, bodies = [], {}
    for bot in BOTS:
        body, info = curl(BASE, bot)
        bodies[bot] = body
        if not info.startswith("200 text/html") or "</main>" not in body:
            problems.append(f"{bot}: home page gave {info}")
    if len(set(bodies.values())) > 1:
        problems.append("different bots get different home pages")
    for name in FOR_BOTS:
        body, info = curl(BASE + name, BOTS[0])
        if not info.startswith("200 ") or not body.strip():
            problems.append(f"{name}: gave {info}")
    if not curl(BASE + "no-such-page/", BOTS[0])[1].startswith("404"):
        problems.append("a missing page doesn't give a 404")
    return problems


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    result = check_live() if sys.argv[1] == "--live" else check_build(Path(sys.argv[1]))
    print("\n".join(result) or "Bots can use this site.")
    sys.exit(bool(result))
