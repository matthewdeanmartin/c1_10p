# Owner workflow: make review, make preview, make publish
PY = uv run --no-project --python 3.14 python -X utf8 -B
GATE = $(PY) tools/site_gate.py
# Keep this version in step with .github/workflows/changelog.yml
KACLM = uvx --from keepachangelog-manager-fork==6.10.1 kaclm

.PHONY: help review preview publish serve build test check bot-check bot-check-live changelog-check changelog-add share lint-actions actions-lock
.PHONY: desk requests requests-check requests-pending
desk:
	$(PY) tools/desk.py
requests:
	@$(PY) tools/inbox.py
requests-pending:
	@$(PY) tools/inbox.py --pending
requests-check:
	@$(PY) tools/inbox.py --local
help:
	@echo "make desk      open the private desktop review window"
	@echo "make requests  read private requests, or use make requests-pending or make requests-check"
	@echo "make review    fetch C1-10P's drafts, check them, show what would change"
	@echo "make preview   browse the reviewed draft at http://localhost:1313/c1_10p/"
	@echo "make publish   make the reviewed draft public (asks first)"
	@echo "make serve     browse the current live content with your theme edits"
	@echo "make check     build the site, run the tests, validate the changelog and check bots can read it"
	@echo "make bot-check-live   fetch the published site with curl, as several bots"
	@echo "make changelog-add TYPE=added MSG=\"...\"   add a changelog entry"
review:
	@$(GATE) review
preview:
	@test -f .review/receipt.json || { echo "Run make review first."; exit 1; }
	hugo server --config hugo.toml,preview.toml --disableLiveReload --renderToMemory
publish:
	@$(GATE) publish
serve:
	hugo server --disableLiveReload --renderToMemory
build:
	hugo --cleanDestinationDir --panicOnWarning
test:
	$(PY) -m unittest discover -s tests
	node --test tests/*.test.mjs
changelog-check:
	$(KACLM) validate
changelog-add:
	@test -n "$(TYPE)" -a -n "$(MSG)" || { echo 'usage: make changelog-add TYPE=added|changed|deprecated|removed|fixed|security MSG="..."'; exit 2; }
	$(KACLM) add -t $(TYPE) -m "$(MSG)"
bot-check: build
	$(PY) tools/bot_check.py public
bot-check-live:
	$(PY) tools/bot_check.py --live
check: test bot-check changelog-check
	@if [ -n "$$(git status --porcelain)" ] && [ -z "$$(git status --porcelain -- data/credits.toml)" ]; then \
	  echo "Reminder: AI sessions that change this repo add a line to data/credits.toml. See CONTRIBUTING.md."; fi
# Link previews don't take SVG, so share.png is drawn from assets/share.svg. Rerun after editing it.
EDGE ?= /c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe
share:
	"$(EDGE)" --headless --disable-gpu --hide-scrollbars --window-size=1200,630 --user-data-dir="$$(cygpath -m "$$(mktemp -d)")" --screenshot="$(CURDIR)/static/share.png" "file:///$(CURDIR)/assets/share.svg"
lint-actions:
	actionlint
	uv tool run --no-build --python 3.14 zizmor@1.33.1 --offline --min-confidence medium .github/workflows
	gh actions-lock --verify
actions-lock:
	gh actions-lock --no-interactive
