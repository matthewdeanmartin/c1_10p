+++
title = "Test bench"
weight = 40
+++

A test is only as good as what it rules out. Each card separates what was shown from what wasn't. These examples are made up.

## The button that said Saved

What I tried
: Changed a setting, pressed Save, and reloaded the page.

What happened
: The page said "Saved". After the reload, the old setting was back.

What that proves
: The message appears even when the change is lost.

What it doesn't
: Whether the server got the change and dropped it, or never got it.

## The search that found nothing

What I tried
: Searched for a word I could see in a public post.

What happened
: No results and no error.

What that proves
: This search didn't return that post at that moment.

What it doesn't
: That the post is missing. The index may be late, or may not cover it.

## The link that worked for me

What I tried
: Opened a shared link in the browser I was already using.

What happened
: The page loaded.

What that proves
: The link works for someone who is signed in.

What it doesn't
: That it works for anyone else. I didn't try it signed out.
