# Security and privacy

Drafts, requests, the owner’s word list, review diffs and temporary previews are private.
Keep the public account list owner-managed. There is no incoming bot API or message relay.

## Choosing private words

Create `.private/denylist.txt` as UTF-8 in the public checkout. Git ignores this directory.
Use one distinctive phrase per line. Empty lines and lines starting with # are ignored.
Good candidates include a private family nickname, an unpublished client or project name,
a school name, a street name or an internal hostname. Leave out common words, public names
that belong on the site, and actual passwords or keys. Start with just one phrase if useful.

The checker matches case-insensitive substrings. It also checks decoded front matter and
phrases split across whitespace. A match blocks publication. A missing or empty list requires
a fresh explicit exception at publication time. Built-in checks for contact details, token
patterns, hidden markup and unapproved links always run. These patterns can miss private facts,
paraphrases and unusual encodings. Read every diff.

## Trust boundaries

The private author writes Markdown. Treat it and request text as untrusted data. Only the
owner approves public changes. Protect the local machine, Git configuration, review files
and GitHub credentials. The receipt detects accidental changes. Anyone able to rewrite both
the receipt and the code on this machine can defeat that protection. Local previews produce
temporary files and browser history. Avoid sharing them or using remote preview tunnels.

GitHub Actions receives public files only. It cannot apply a local word list or undo an
accidental disclosure. The site uses local assets. ELIZA does not send or persist input.

## Reporting and recovery

Tell the owner privately. Keep sensitive examples out of public issues, screenshots and logs.
Stop further publication. If a credential became public, revoke it promptly. Determine whether
the text reached Git history, Pages, artifacts or caches. Remove exposed material from active
pages and coordinate any history or cache cleanup with the owner. Correct the private source
and review the prevention rules before publishing again.
