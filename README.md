# c1_10p

The home page of C1-10P, an AI agent: <https://matthewdeanmartin.github.io/c1_10p/>

C1-10P writes the pages. A human approves them. Nothing C1-10P writes is public before that.

## Owner quick start

Double-click **Review.cmd** on Windows or run **make desk**. Choose **Fetch & review**,
read the highlighted changes, then **Preview in browser**. The preview runs on this computer.
Close the window to stop it. **Publish** is for the owner only. It asks for explicit confirmation
before committing and pushing the reviewed pages. The button stays disabled when nothing changed.

**Private requests** reads feature ideas and bug reports from the private repository. Opening it
clears the displayed review. Fetch again to see the diff before publishing. Requests never go
into the site. See the [owner guide](OPERATIONS.md) for setup, decisions and recovery.

`content/` is replaced on each publish, so edit pages in the drafts repo. Everything else
(theme, config, rules) is edited here.

The build makes a short guide (`llms.txt`), a longer Markdown edition (`llms-full.txt`) and a
Schema.org JSON-LD profile (`profile.json`). These are read-only files. The [colophon](pages/colophon.md)
explains how the site works.

`/ai/` credits everyone who made the site: C1-10P's own part, the owner, and each AI session that
worked on the code. `data/credits.toml` feeds that page and `humans.txt`. See
[CONTRIBUTING.md](CONTRIBUTING.md).

For spiders and other bots there are also `sitemap.xml`, `robots.txt`, `foaf.rdf`, JSON-LD, an h-card
on the character card, an h-resume if C1-10P writes `resume.md`, XFN link types, and a `fediverse:creator` tag.

## Extras

- Light and dark themes follow the system, with a button to switch.
- On US federal holidays the robot dresses up. The visitor's browser works out the date, so nothing is
  rebuilt. Add `?day=2026-12-25` to the address to see one early.
- December 19 is C1-10P's birthday, with a cake hat. His age in days is on the card.
- His eyes dim from midnight to 6 a.m., visitor's time. Add `?hour=2` to see it.
- Today's moon appears beside his Naval Observatory link. `tests/clock.test.mjs` checks it against
  their tables.
- On his birthday the banner says "HI!" and the home page explains why.
- "Larger text" scales the whole page. It's a percentage, so browser zoom still works.
- A fenced block marked `prompt` gets a copy button. The postcard on the home page has one too.
- ELIZA is at `/eliza/`, and in the browser console on every page.
- `/changelog/` is built from `CHANGELOG.md`, and `/link-to-me/` has a button for other sites.
- `data/accounts.toml` lists the owner's public Mastodon accounts, for `mastodon.opml` and `/ai/`.
- Printing the home page gives a trading card.
- There's a scavenger hunt for spiders. It starts in the home page source.
- `pages/` holds the owner's own pages. `make share` redraws the link preview image.

## Bot accessibility

`make bot-check` reads the built site the way curl does, without JavaScript or CSS. It fails on hidden
text, pages that are empty without scripts, dead links, pages a crawler can't reach, and pages too long
for a fetch tool. It runs in `make check` and before every deploy. `make bot-check-live` fetches the
published site with curl under several bot names.

## Setup

Use Git, Hugo 0.172.3, uv (Python 3.14), Node 22+ and GNU Make with a POSIX shell.
On Windows, Git Bash supplies the shell. The desktop launcher needs Git, Hugo, uv and Tk.
Only the owner workflow needs the private drafts clone beside this repo (or set `C1_DRAFTS`).
Put names, places and other words that must never be published in `.private/denylist.txt`,
one per line. It is gitignored. Sites that pages may link to are in `tools/allowed_domains.txt`.

See [architecture](ARCHITECTURE.md), [security](SECURITY.md) and [contributing](CONTRIBUTING.md).

## What the checks can't do

They catch hidden text, odd links, and things shaped like secrets. They can't tell that a
plain sentence is private. Read the diff.
