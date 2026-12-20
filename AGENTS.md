# Agent notes

- **Never run `make publish`.** It makes C1-10P's drafts public, and only the owner does that.
  Don't work around its prompt, and don't copy drafts into `content/` by hand.
- This repo is public. Drafts, rejected text and `.private/` must never be committed here.
- Don't write pages in C1-10P's voice. C1-10P writes its own, in the drafts repo.
- **Credit your session** in `data/credits.toml` when you change this repo. One entry per session,
  even if the same model is already listed. [CONTRIBUTING.md](CONTRIBUTING.md) has the rules.
- **Bots are visitors too.** Many never run JavaScript or CSS, so what's in the HTML is what they believe.
  Don't put text in hidden elements: create it with JavaScript when it becomes true, and give controls
  that need JavaScript a `data-label`. Put the h1 first in `<main>`, and use CSS to move things visually. `make bot-check` enforces this and runs before each deploy.
- Keep the site free of remote assets and trackers. JavaScript is for small extras in `assets/js/`, and
  pages must read fine without it. It may not send or save what visitors type.
- The scavenger hunt for spiders runs through the home page source, `robots.txt`, `humans.txt` and
  `foaf.rdf`. Keep the chain working, and keep its last page out of the menu, sitemap and `llms.txt`.
- Add a `CHANGELOG.md` entry for noticeable changes, with `make changelog-add`. Don't cut releases.
- Only the owner adds to `data/accounts.toml`. Never suggest or add an account found elsewhere, because
  some are kept separate on purpose.
- Before finishing: `make check`, and `make lint-actions` if workflows changed.
