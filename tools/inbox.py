"""Read private requests as plain text. Nothing here feeds Hugo or publication."""
import argparse
import re
import sys
import tomllib

import site_gate as gate

STATES = {"proposed", "needs-info", "accepted", "declined", "implemented", "verified"}


def ticket(name, raw):
    path = re.fullmatch(r"(features|bugs)/([a-z0-9]+(?:-[a-z0-9]+)*)\.md", name)
    if not path or len(name) > 80 or raw is None:
        raise ValueError("Expected an ordinary features/name.md or bugs/name.md file")
    text = raw.decode("utf-8").replace("\r\n", "\n")
    if any(list(gate.bad_characters(line)) for line in text.split("\n")):
        raise ValueError("Remove control or invisible characters")
    front, sep, body = text.removeprefix("+++\n").partition("\n+++\n")
    if not text.startswith("+++\n") or not sep or not body.strip():
        raise ValueError("Expected TOML between +++ lines and a description")
    meta = tomllib.loads(front)
    if set(meta) != {"title", "status"} or meta["status"] not in sorted(STATES):
        raise ValueError("Expected title and a valid status")
    title = meta["title"]
    if not isinstance(title, str) or not title.strip() or len(title) > 120 or list(gate.bad_characters(title)):
        raise ValueError("Expected a one-line title of at most 120 characters")
    return f'[{meta["status"]}] {title}\n{name}\n\n{body.strip()}'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--local", action="store_true")
    parser.add_argument("--pending", action="store_true")
    args = parser.parse_args()
    if args.local:
        files = gate.files_in(gate.DRAFTS / "requests")
    else:
        gate.git(gate.DRAFTS, "fetch", "--quiet", "origin")
        files = gate.files_in_commit(gate.DRAFTS, gate.DRAFTS_REF, "requests")
    errors = shown = 0
    for name, raw in sorted(files.items()):
        if name == "README.md":
            continue
        try:
            entry = ticket(name, raw)
        except ValueError as error:
            print(f"{ascii(name)}: {error}")
            errors += 1
            continue
        if args.pending and entry.startswith(("[verified]", "[declined]")):
            continue
        shown += 1
        if not args.local:
            print(entry, "\n" + "─" * 60)
    if errors:
        sys.exit(f"{errors} invalid request(s)")
    print(f"{shown} request(s)")


if __name__ == "__main__":
    main()
