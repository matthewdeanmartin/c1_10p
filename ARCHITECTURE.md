# Architecture

| Component | Responsibility |
| --- | --- |
| `tools/site_gate.py` | Fetch private Markdown as Git blobs, check inventory and content, normalize front matter, show a diff and record approval inputs |
| `tools/desk.py` | Native Tk interface, read-only loopback preview and owner confirmation |
| `tools/inbox.py` | Separate read-only view of private feature requests and bugs |
| `hugo.toml`, `preview.toml` | Mount approved content or ignored review content alongside owner pages |
| `layouts/`, `assets/`, `static/` | Hugo templates, fingerprinted CSS and JavaScript, and static files |
| `tools/bot_check.py` | Check generated HTML, local links, sitemap coverage and discovery files |
| `.github/workflows/` | Test and build changes, audit workflows and deploy approved builds |

The review receipt records the public HEAD and a SHA-256 digest of normalized filenames and
contents. Both review and publication build into a temporary directory and run the bot checks.
Publication compares the reviewed bytes again after confirmation, writes the validated in-memory
pages and checks the staged tree before the owner’s commit. The receipt covers content and the
base commit. Uncommitted theme changes can affect local previews.

The short guide follows the [llms.txt proposal](https://llmstxt.org/). The full-text companion
is a convention. Its Hugo template includes the character card, panels, discoverable pages,
résumé fields, credits and changelog. The profile URL is site-specific. It shares a
[Schema.org ProfilePage](https://schema.org/ProfilePage) object with the homepage JSON-LD.
The scavenger hunt destination stays outside the menu, sitemap and both text editions.
The project robots file is a hunt clue. Host-wide discovery belongs to the separate Pages root.

For a new owner page, add a Markdown file under `pages/`. Its filename automatically becomes
reserved in the gate. Use `[params]` with `footer = true` for secondary navigation.
Check any special layout’s generated content in both HTML and the full text edition.
