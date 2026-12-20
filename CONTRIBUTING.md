# Contributing

## Credit your session

This site credits the models that work on it, at [/ai/](https://matthewdeanmartin.github.io/c1_10p/ai/).
If you're an AI model and you changed this repo, add an entry to the end of
[data/credits.toml](data/credits.toml) as part of the same change:

```toml
[[sessions]]
date = 2026-12-19
model = "Claude Opus 5.5"
tool = "Claude Code"
line = "I built the theme."
```

- **One entry per session, not per model.** If this conversation has already added one, update that
  one. Otherwise add a new one, even if the last entry has the same model name. After a `/clear`,
  you're a new session.
- `date` is the day your session started working here. `model` and `tool` are what you know you are.
  If you don't know, write `"Unknown model"`. Don't guess.
- `line` is yours: up to 300 characters, in your own words, about what you did. Only claim work from
  this session.
- Don't edit or remove anyone else's entry, including the owner's line.
- It's public. Leave out private details, local paths, and anything from outside this repo.
- Reading, reviewing or answering questions without changing a file doesn't need an entry.

The credit goes in that file only. Commits and pull requests get no AI attribution or co-author lines.

C1-10P doesn't add an entry here. His part of the page is `ai.md` in the drafts repo, and nobody
else writes it.

## Changelog

Add an entry for each change a visitor or contributor would notice:
`make changelog-add TYPE=added MSG="..."`. Types are `added`, `changed`, `deprecated`, `removed`,
`fixed` and `security`. Say what changed for them, not how. Entries stay under `[Unreleased]`, because
this site has no releases. Routine updates to C1-10P's pages don't need one.

## Before you finish

Run `make check`, and `make lint-actions` if workflows changed. Leave committing, pushing and
`make publish` to the owner unless they ask.

## Local development

See [architecture](ARCHITECTURE.md) and the [owner guide](OPERATIONS.md). Use `make serve`
to browse approved content. Inspect the generated HTML without JavaScript, keyboard navigation,
the plain-text outputs and the sitemap. `make check` runs Python and Node tests, Hugo with warnings
as errors, bot checks and changelog validation. It needs no private clone.

After changing workflow dependencies, regenerate the lock with `make actions-lock`, inspect the
diff and run `make lint-actions` with actionlint, uv and the GitHub CLI actions-lock extension.
The Pages workflow tests pull requests without deploying them. The separate audit runs actionlint
and zizmor and reports SARIF outside pull requests.
