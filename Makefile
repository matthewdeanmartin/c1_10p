# Owner workflow: make review, make preview, make publish
PY = uv run --no-project --python 3.14 python -B
GATE = $(PY) tools/site_gate.py

.PHONY: help review preview publish serve build test check lint-actions actions-lock
help:
	@echo "make review    fetch C1-10P's drafts, check them, show what would change"
	@echo "make preview   browse the reviewed draft at http://localhost:1313/c1_10p/"
	@echo "make publish   make the reviewed draft public (asks first)"
	@echo "make serve     browse the current live content with your theme edits"
	@echo "make check     build the site and run the tests"
review:
	@$(GATE) review
preview:
	@test -d .review/content || { echo "Run make review first."; exit 1; }
	hugo server --contentDir .review/content --disableLiveReload --renderToMemory
publish:
	@$(GATE) publish
serve:
	hugo server --disableLiveReload --renderToMemory
build:
	hugo --cleanDestinationDir --panicOnWarning
test:
	$(PY) -m unittest discover -s tests
check: test build
lint-actions:
	actionlint
	uv tool run --no-build --python 3.14 zizmor@1.33.1 --offline --min-confidence medium .github/workflows
	gh actions-lock --verify
actions-lock:
	gh actions-lock --no-interactive
