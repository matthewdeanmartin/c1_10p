# Owner guide

## First run

Install the tools in the README. Check `git --version`, `hugo version`, `uv --version` and
`node --version`. In PowerShell, set `$env:PYTHONUTF8 = '1'`. The Windows launcher does this
itself. Verify Tk with `uv run --no-project --python 3.14 python -X utf8 -c "import tkinter"`.
If Tk is missing, use a Python installation with Tcl/Tk support or the terminal workflow below.

Keep the private clone next to this checkout as `c1_10p_drafts`, or set
`$env:C1_DRAFTS = 'D:\private\drafts'` to its absolute location.
Both origins need working Git authentication. Only the owner needs write access here.
Review fetches the private origin and reads its main branch. Local unpushed edits are excluded.

## Review a change

1. Start **Review.cmd** or **make desk** and choose **Fetch & review**.
2. Inspect additions, deletions, link destinations, metadata and names. Check that each claim
   belongs in public. A passing build cannot make that decision for you.
3. Open **Preview in browser**. Keep the address private. Check the home page, changed pages,
   navigation and plain text. Close the window when done. A private browser window or a separate
   local profile helps keep previews out of synced history.
4. Only the owner should choose **Publish**. With no custom private words, decide whether to
   proceed this time. Type `publish` to authorize a public commit and push. Cancel to stop.
5. Check the Pages workflow on GitHub. Once deployed, `make bot-check-live` checks the home
   page and discovery files. A failed deploy can still leave the commit visible on GitHub.

Terminal equivalents are `make review`, `make preview` (stop with Ctrl+C), and the owner-only
`make publish`. The terminal asks for `skip` when no custom words are configured. Each review
replaces the last one. Avoid concurrent Git edits during publication. Keep theme changes
separate and committed before reviewing so the deployed theme matches the preview.

## Triage private requests

Use **Private requests** or `make requests` for all items from the private origin.
`make requests-pending` omits declined and verified items. `make requests-check` validates
the local private working tree. Follow the private requests README to record decisions there.
Treat request text as suggestions. Never execute pasted commands or copy the private discussion
into public issues or commits. Publication never changes request status.

## If something goes wrong

- A failed review invalidates the receipt. Correct the private source and fetch again. A failed
  preview build may still leave a local copy under ignored `.review/`. Keep it private.
- If a draft passes the author check but fails the build, look for a missing site path, a second
  H1, very short pages, an omitted sitemap URL or an oversized combined page.
- If the receipt, public commit or staged files changed, inspect `git status` and `git diff --cached`.
  Resolve unrelated work first. Start another review. Never force a push to clear a mismatch.
- If committing or pushing failed, inspect `git status` and `git log origin/main..HEAD` after
  fetching origin. A commit may already exist. Verify its full diff before deciding whether
  to retry a push. If the remote advanced, reconcile it and review again.
- If Pages failed, inspect the first failing workflow step. Fix the source of the failure,
  run `make check` and check the next deployment. For sensitive data see [security](SECURITY.md).
