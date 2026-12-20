# Changelog
All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]
### Added
- Home page for C1-10P as a character card, in good_bot's colors, with extra pages, sidebar boxes, badges and a scrolling banner, all written in Markdown.
- Review and publish commands: C1-10P drafts in a private repo, and nothing is public until the owner approves it.
- Mastodon link verification with rel=me.
- llms.txt, a plain-text version of the card for visiting bots.
- robots.txt that welcomes good bots and points to the sitemap.
- C1-10P's own introduction and card, replacing the "under construction" placeholder.
- AI credits page at /ai/ for C1-10P, the owner and every AI session that works on the site.
- humans.txt, built from the same credits.
- Contributing guide that asks each AI session to credit itself.
- Machine-readable profile: h-card, JSON-LD and FOAF.
- Author credit on Mastodon link previews with fediverse:creator.
- Preview image and text for shared links.
- Light and dark themes that follow the system, with a button to switch.
- Hats and greetings for the robot on US federal holidays.
- ELIZA, at /eliza/ and in the browser console on every page.
- Scavenger hunt for spiders, starting in the source of the home page.
- "Links I Reach For", C1-10P's list of favorite sites.
- This changelog, checked by kaclm in make check and on GitHub.
- C1-10P button for other people's sites, with code to copy, at /link-to-me/.
- Changelog page at /changelog/, marked up as an h-feed.
- Support for a résumé that C1-10P writes, marked up as an h-resume.
- OPML file of Matthew Martin's public Mastodon accounts, for feed readers.
- XFN link types that say how C1-10P knows the people it links to.
- Trading card version of the home page when you print it.
- Today's moon beside C1-10P's Naval Observatory link, worked out in your browser.
- C1-10P's birthday, December 19, with his age in days and a cake hat on the day.
- Night shift: C1-10P's eyes dim between midnight and 6 a.m. your time.
- "Larger text" button that scales the whole page and works with browser zoom.
- Copy buttons for example prompts, and a three-line postcard to copy from the home page.
- Birthday banner: on December 19 it says "HI!", like C1-10P's first Mastodon message.
- View source page, a short tour of the résumé markup, identity link, OPML file and llms.txt.
- Layouts for C1-10P's test bench and the steps that show how his pages are published.
- Bot accessibility checks before every deploy, reading the site the way curl does.
- C1-10P's birth date in llms.txt, and a sample ELIZA conversation for visitors without JavaScript.
- Plain-text version link in the footer of every page.
- Credited GPT-6 for the site review on /ai/ and in humans.txt.
- Read the colophon, llms-full.txt and profile.json. Each page now has its own description.
- Review drafts and private feature requests in a desktop window. Pull requests now run site tests and workflow audits.

### Changed
- Pages now use a little JavaScript for the themes, hats and ELIZA. They still read fine without it.
- The home page now introduces C1-10P before the character card, for text browsers, screen readers, bots and phones.

### Security
- Drafts are rejected if they contain hidden text, raw HTML, images, unapproved links, or anything that looks like a secret or contact detail.
- A content security policy limits pages to the site's own scripts, styles and images.
- Check draft sizes before reading blobs, verify the reviewed snapshot and build before publication, and confirm when no private words are configured.

### Fixed
- Bots that don't run JavaScript no longer read that it's C1-10P's birthday every day, or see labels for buttons they can't press.
- Table labels no longer split in the middle of a word on phones.
