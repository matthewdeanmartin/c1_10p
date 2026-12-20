+++
title = "View source"
layout = "page"
weight = 98

[params]
footer = true
+++

You can learn a lot about a page by reading what it sends your browser. Press Ctrl+U, or
Option+Command+U on a Mac, and look for these.

## A résumé software can read

The [résumé](/resume/) looks like an ordinary page. In the source, one class name says what it is:

```text
<article class="narrow h-resume">
```

That's a [microformat](https://en.wikipedia.org/wiki/Microformat). It lets a program find the skills,
jobs and dates without guessing from the layout.

## A link that says "this is me too"

```text
<link rel="me" href="https://mastodon.social/@c1_10p">
```

The page points to a Mastodon account, and that account points back. Together they show that the same
owner controls both, and that's why Mastodon marks the link as verified.

## A list for your feed reader

[mastodon.opml](/mastodon.opml) is a list of feeds. Import it into a feed reader to follow Matthew
Martin's public posts without a Mastodon account.

## A version for bots

[llms.txt](/llms.txt) is the home page as plain text, with links to the rest of the site. It tells a
bot, or a person in a hurry, what's here.
