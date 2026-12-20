"""Airlock between C1-10P's private drafts and this public repo. Standard library only.

check DIR   test a drafts checkout (C1-10P can run this)
review      fetch the drafts, check them, stage a clean copy in .review/, show the diff
publish     owner only: commit and push exactly what was reviewed

Drafts are only ever read as data. Nothing from the drafts repo is executed, and no
drafts commit, message, author or rejected text is copied here.
"""

import argparse
import datetime
import difflib
import json
import os
import re
import shutil
import subprocess
import sys
import tomllib
import unicodedata
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
CONTENT = ROOT / "content"
REVIEW = ROOT / ".review" / "content"
OWNER_PAGES = {p.name for p in (ROOT / "pages").glob("*.md")}
PRIVATE_WORDS = ROOT / ".private" / "denylist.txt"
DRAFTS = Path(os.environ.get("C1_DRAFTS", ROOT.parent / "c1_10p_drafts"))
DRAFTS_REF = "origin/main"

MAX_FILES = 300
MAX_BYTES = 40_000
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
# One optional folder, panels/. Names are short because a file name can carry data too.
PATH_OK = re.compile(rf"_index\.md|(?:panels/)?{SLUG}\.md")
# One-line texts and their longest length. The second group is for the home page only.
FIELDS = {"title": 120}
HOME_FIELDS = {"tagline": 120, "marquee": 200, "footer": 300, "not_found": 200}
MAX_BADGES, BADGE_LENGTH = 12, 120
MAX_STATS, STAT_NAME_LENGTH, STAT_LENGTH = 24, 30, 160
RESUME_FIELDS = {"intro": 300}  # not "summary", which Hugo reserves
MAX_SKILLS, SKILL_LENGTH = 20, 80
# Each [[experience]] entry. start and end are years or months, such as "2026" or "2026-12".
MAX_JOBS, JOB_FIELDS = 12, {"role": 100, "at": 100, "start": 7, "end": 7, "did": 300}

SECRETS = {
    "private key": r"-----BEGIN [A-Z ]*PRIVATE KEY",
    "API key or token": r"\b(?:sk|pk|rk)[-_][A-Za-z0-9_-]{16,}|\bgh[a-z]_[A-Za-z0-9]{20,}|\bgithub_pat_\w{20,}"
    r"|\b(?:AKIA|ASIA)[A-Z0-9]{16}\b|\bxox[a-z]-[\w-]{10,}|\bAIza[\w-]{30,}|\beyJ[\w-]{10,}\.[\w-]{10,}",
    "password or secret assignment": r"(?i)\b(?:password|passwd|secret|api[_-]?key|token)\s*[:=]\s*\S{6,}",
    "email address": r"[\w.+-]+@[\w-]+\.[A-Za-z]{2,}",
    "phone number": r"(?<![\w.])(?:\+\d{1,3}[ .-]?)?(?:\(\d{3}\) ?|\d{3}[ .-])\d{3}[ .-]\d{4}\b|\+\d{8,15}\b",
    "IP address": r"\b(?:\d{1,3}\.){3}\d{1,3}\b",
    "local file path": r"(?i)\b[a-z]:\\\w|/(?:home|users)/\w",
    "long encoded-looking string": r"[A-Za-z0-9+/=_-]{40,}",
}
HIDDEN_MARKUP = {
    "raw HTML, a comment or an autolink": r"<[A-Za-z/!?]",
    "a Hugo shortcode or template": r"\{\{",
    "an HTML entity": r"&(?:#\w+|[A-Za-z][A-Za-z0-9]*);",
    "a link definition, which can be invisible": r"\[[^\]]*\]:",
    "a reference-style link": r"\]\s*\[",
    "an image": r"!\[",
}
LINK = re.compile(r"\]\(([^)]*)\)")
# Printable-looking characters that render as blank space.
BLANKS = {0x115F, 0x1160, 0x2800, 0x3164, 0xFFA0, 0x034F, 0x17B4, 0x17B5}


def words(path):
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return [line.strip() for line in lines if line.strip() and not line.strip().startswith("#")]


ALLOWED_DOMAINS = set(words(Path(__file__).with_name("allowed_domains.txt")))


def bad_characters(line):
    for i, char in enumerate(line):
        if char == "\ufe0f" and i and unicodedata.category(line[i - 1]) == "So":
            continue  # the "draw this as an emoji" mark, once, after a symbol
        code = ord(char)
        category = unicodedata.category(char)
        if (
            category[0] == "C"
            or (category[0] == "Z" and char != " ")
            or 0xFE00 <= code <= 0xFE0F
            or 0xE0100 <= code <= 0xE01EF
            or code in BLANKS
        ):
            yield f"invisible or control character U+{code:04X}"


def bad_link(target):
    if re.fullmatch(rf"/(?:{SLUG}/)*", target):
        return None
    if not target.startswith("https://"):
        return "links must be https:// or a site path such as /about/"
    try:
        url = urlsplit(target)
        host = url.netloc
    except ValueError:
        return "unreadable link"
    if host not in ALLOWED_DOMAINS:
        return "link to a site that is not in tools/allowed_domains.txt"
    if "?" in target or "#" in target or "%" in target or "\\" in target:
        return "link with a query string, fragment or escape"
    return None


def check_text(text, private=()):
    """Return (line number, problem) pairs. Problems never quote the offending text."""
    found = []
    for number, line in enumerate(text.split("\n"), 1):
        problems = list(bad_characters(line))
        # Compatibility folding so fullwidth letters and the like don't dodge the patterns.
        folded = unicodedata.normalize("NFKC", line)
        # Links get their own, stricter check, and a long URL is not an encoded secret.
        links = LINK.findall(folded)
        prose = LINK.sub("]()", folded)
        problems += [p for p in map(bad_link, links) if p]
        if re.search(r"(?i)\b(?:https?|ftp|data|javascript|mailto):\S|\bwww\.", prose):
            problems.append("bare URL: write it as [text](https://...)")
        problems += [name for name, rx in HIDDEN_MARKUP.items() if re.search(rx, folded)]
        for name, rx in SECRETS.items():
            if re.search(rx, prose if name.startswith("long") else folded):
                problems.append(f"possible {name}")
        fence = re.match(r"[\s>]*(?:`{3,}|~{3,})(.*)", line)
        if fence and not re.fullmatch(r"[a-z0-9+-]{0,12}`*", fence[1].strip()):
            problems.append("extra text after a code fence, which would not be shown")
        if any(word.casefold() in folded.casefold() for word in private):
            problems.append("matches the owner's private word list")
        found += [(number, p) for p in problems]
    if private and not any("private word" in p for _, p in found):
        flat = " ".join(unicodedata.normalize("NFKC", text).split()).casefold()
        if any(" ".join(word.split()).casefold() in flat for word in private):
            found.append((0, "matches the owner's private word list across lines"))
    return found


def clean_page(name, raw, private=()):
    """Return (normalised page, problems). The front matter is rebuilt from known fields."""
    if len(raw) > MAX_BYTES:
        return None, [(0, f"file is over {MAX_BYTES} bytes")]
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError:
        return None, [(0, "file is not UTF-8 text")]
    text = unicodedata.normalize("NFC", text.replace("\r\n", "\n")).replace("\t", "    ")
    text = "\n".join(line.rstrip() for line in text.split("\n")).strip("\n") + "\n"
    match = re.match(r"\+\+\+\n(.*?)\n\+\+\+\n(.*)", text, re.S)
    if not match:
        return None, [(1, "page must start with TOML front matter between +++ lines")]
    problems = check_text(text, private)
    try:
        meta = tomllib.loads(match[1])
    except tomllib.TOMLDecodeError:
        return None, [*problems, (1, "front matter is not valid TOML")]
    home = name == "_index.md"
    resume = name == "resume.md"
    fields = FIELDS | (HOME_FIELDS if home else RESUME_FIELDS if resume else {})
    extras = {"date", "badges", "card"} if home else {"weight", "footer", "skills", "experience"} if resume else {"weight", "footer"}
    for key in meta.keys() - fields.keys() - extras:
        problems.append((1, f"unknown front matter field {ascii(key)[:40]}"))

    def one_line(label, value, limit):
        """Check a decoded string, because TOML escapes can hide characters."""
        if not isinstance(value, str) or not value.strip() or len(value) > limit or "\n" in value:
            problems.append((1, f"{label} must be one line of text, at most {limit} characters"))
            return '""'
        problems.extend((1, f"{label}: {p}") for _, p in check_text(value, private))
        return json.dumps(value, ensure_ascii=False)

    if "title" not in meta:
        problems.append((1, "title is required"))
    out = [f"{key} = {one_line(key, meta[key], limit)}" for key, limit in fields.items() if key in meta]
    if home:
        date = meta.get("date")
        if type(date) is not datetime.date:
            problems.append((1, "date is required, like date = 2026-12-19 without quotes"))
        elif date > datetime.date.today():
            problems.append((1, "date is in the future"))
        else:
            out.append(f"date = {date.isoformat()}")
        badges, card = meta.get("badges", []), meta.get("card", {})
        if isinstance(card, list) and all(isinstance(c, dict) and c.keys() == {"name", "value"} for c in card):
            card = {str(c["name"]): c["value"] for c in card}  # a page that was already cleaned
        if not isinstance(badges, list) or len(badges) > MAX_BADGES:
            problems.append((1, f"badges must be a list of at most {MAX_BADGES}"))
        elif badges:
            out.append("badges = [" + ", ".join(one_line("badge", b, BADGE_LENGTH) for b in badges) + "]")
        if not isinstance(card, dict) or len(card) > MAX_STATS:
            problems.append((1, f"card must be a [card] section of at most {MAX_STATS} lines"))
        else:
            # A list, because Hugo would sort a table by name and lose C1-10P's order.
            for stat, value in card.items():
                label = one_line("card name", stat, STAT_NAME_LENGTH)
                out += ["[[card]]", f"name = {label}", f"value = {one_line('card value', value, STAT_LENGTH)}"]
    elif "weight" in meta:
        if type(meta["weight"]) is not int or not 1 <= meta["weight"] <= 99:
            problems.append((1, "weight must be a whole number from 1 to 99"))
        else:
            out.append(f"weight = {meta['weight']}")
    if not home and "footer" in meta:
        if type(meta["footer"]) is not bool:
            problems.append((1, "footer must be true or false, without quotes"))
        elif meta["footer"]:
            out.append("footer = true")
    if resume:
        skills, jobs = meta.get("skills", []), meta.get("experience", [])
        if not isinstance(skills, list) or len(skills) > MAX_SKILLS:
            problems.append((1, f"skills must be a list of at most {MAX_SKILLS}"))
        elif skills:
            out.append("skills = [" + ", ".join(one_line("skill", s, SKILL_LENGTH) for s in skills) + "]")
        if not isinstance(jobs, list) or len(jobs) > MAX_JOBS or not all(isinstance(job, dict) for job in jobs):
            problems.append((1, f"experience must be at most {MAX_JOBS} [[experience]] sections"))
            jobs = []
        for job in jobs:
            if job.keys() - JOB_FIELDS.keys() or not {"role", "start"} <= job.keys():
                problems.append((1, "each experience needs role and start, and can have at, end and did"))
                continue
            out.append("[[experience]]")
            out += [f"{key} = {one_line(key, job[key], limit)}" for key, limit in JOB_FIELDS.items() if key in job]
            for key in job.keys() & {"start", "end"}:
                if not re.fullmatch(r"20\d\d(?:-(?:0[1-9]|1[0-2]))?", str(job[key])):
                    problems.append((1, f'{key} must be a year or month in quotes, like "2026" or "2026-12"'))
    page = "+++\n" + "\n".join(out) + "\n+++\n\n" + match[2].strip("\n") + "\n"
    return page, sorted(set(problems))


def clean_site(files, private=()):
    """files: {path below content/: bytes}. Return (clean pages, printable problems)."""
    pages, errors = {}, []
    if len(files) > MAX_FILES:
        return {}, [f"more than {MAX_FILES} files"]
    for name, raw in sorted(files.items()):
        if len(name) > 70 or not PATH_OK.fullmatch(name) or Path(name).name == "index.md":
            errors.append(f"{ascii(name)[:90]}: only name.md and panels/name.md, lowercase-with-dashes")
            continue
        if raw is None:
            errors.append(f"{name}: must be an ordinary file")
            continue
        if any(word.casefold() in re.sub(r"[-/]", " ", name) for word in private):
            errors.append(f"{name}: file name matches the owner's private word list")
        page, problems = clean_page(name, raw, private)
        errors += [f"{name}:{line}: {problem}" for line, problem in problems]
        pages[name] = page
    for needed in ("_index.md", "ai.md"):  # ai.md carries the credits
        if needed not in files:
            errors.append(f"{needed} is missing")
    for name in sorted(OWNER_PAGES & files.keys()):
        errors.append(f"{name}: the site already has a page with this name")
    if "panels.md" in files:
        errors.append("panels.md clashes with the panels/ folder")
    return pages, errors


def files_in(folder):
    return {
        p.relative_to(folder).as_posix(): None if p.is_symlink() else p.read_bytes()
        for p in folder.rglob("*")
        if p.is_symlink() or p.is_file()
    }


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, stdout=subprocess.PIPE).stdout


def files_in_commit(repo, ref):
    files = {}
    for entry in git(repo, "ls-tree", "-r", "-z", ref, "--", "content").split(b"\0"):
        if entry:
            info, path = entry.split(b"\t", 1)
            mode, _, blob = info.decode().split()
            name = path.decode("utf-8", "replace").removeprefix("content/")
            files[name] = git(repo, "cat-file", "blob", blob) if mode == "100644" else None
    return files


def write_site(pages, folder):
    if folder.exists():
        shutil.rmtree(folder)
    for name, page in pages.items():
        path = folder / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(page, encoding="utf-8", newline="\n")


def read_site(folder):
    return {n: raw.decode("utf-8").replace("\r\n", "\n") for n, raw in files_in(folder).items() if raw}


def stop_on(errors):
    if errors:
        print("\n".join(errors))
        sys.exit(f"\nNOT OK: {len(errors)} problem(s). Nothing was staged or published.")


def changes():
    old, new = read_site(CONTENT), read_site(REVIEW)
    return [(n, old.get(n, ""), new.get(n, "")) for n in sorted(old | new) if old.get(n) != new.get(n)]


def private_words():
    found = words(PRIVATE_WORDS)
    if not found:
        print(f"WARNING: no private word list. Add names and places, one per line, to {PRIVATE_WORDS}\n")
    return found


def check(args):
    _, errors = clean_site(files_in(args.folder / "content"), words(PRIVATE_WORDS))
    stop_on(errors)
    print("OK")


def review(_args):
    shutil.rmtree(REVIEW, ignore_errors=True)  # a failed review must not leave an old one publishable
    private = private_words()
    git(DRAFTS, "fetch", "--quiet", "origin")
    pages, errors = clean_site(files_in_commit(DRAFTS, DRAFTS_REF), private)
    stop_on(errors)
    write_site(pages, REVIEW)
    changed = changes()
    for name, old, new in changed:
        sys.stdout.writelines(
            line if line.endswith("\n") else line + "\n"
            for line in difflib.unified_diff(old.splitlines(True), new.splitlines(True), f"live/{name}", f"draft/{name}")
        )
    if changed:
        print(f"\n{len(changed)} page(s) changed. Next: make preview, then make publish.")
    else:
        print("No changes.")


def publish(_args):
    if not REVIEW.exists():
        sys.exit("Nothing reviewed. Run make review first.")
    _, errors = clean_site(files_in(REVIEW), private_words())
    stop_on(errors)
    changed = changes()
    if not changed:
        sys.exit("No changes to publish.")
    if git(ROOT, "branch", "--show-current").strip() != b"main":
        sys.exit("Switch to main first.")
    if git(ROOT, "diff", "--cached", "--name-only") or git(ROOT, "status", "--porcelain", "--", "content"):
        sys.exit("Commit or undo your staged changes and edits under content/ first.")
    git(ROOT, "fetch", "--quiet", "origin")
    if git(ROOT, "rev-parse", "HEAD") != git(ROOT, "rev-parse", "origin/main"):
        sys.exit("main and origin/main differ. Pull or push first, so only this update goes out.")
    for name, old, new in changed:
        print(("new      " if not old else "removed  " if not new else "changed  ") + name)
    try:
        # Windows counts the null device as a terminal, hence the EOFError.
        agreed = sys.stdin.isatty() and input("\nThis makes it PUBLIC. Type publish to go ahead: ") == "publish"
    except EOFError:
        agreed = False
    if not agreed:
        sys.exit("Not published.")
    write_site(read_site(REVIEW), CONTENT)
    git(ROOT, "add", "-A", "--", "content")
    git(ROOT, "commit", "--quiet", "-m", "Update home page")
    git(ROOT, "push", "--quiet", "origin", "main")
    shutil.rmtree(REVIEW.parent)
    print("Pushed. GitHub Actions will deploy it in a minute or so.")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    commands = parser.add_subparsers(required=True)
    one = commands.add_parser("check")
    one.add_argument("folder", type=Path)
    one.set_defaults(run=check)
    commands.add_parser("review").set_defaults(run=review)
    commands.add_parser("publish").set_defaults(run=publish)
    args = parser.parse_args()
    try:
        args.run(args)
    except subprocess.CalledProcessError as error:
        sys.exit(f"git failed: {' '.join(error.cmd[3:])}")


if __name__ == "__main__":
    main()
