import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import bot_check as bots  # noqa: E402

TEXT = "C1-10P is a personal assistant who likes old software and small websites."


def page(body=f"<p>{TEXT}</p>", head="", links='<a href="about/">About</a><a href="llms.txt">Text</a>', before=""):
    return (
        f'<!doctype html><html lang="en"><head><title>T</title><meta name="description" content="D">{head}</head>'
        f"<body>{links}<main>{before}<h1>Hi</h1>{body}</main></body></html>"
    )


class BotCheck(unittest.TestCase):
    def problems(self, **changes):
        """Build a tiny good site, change some files, and check it. None deletes a file."""
        site = {
            "index.html": page(),
            "about/index.html": page(links=""),
            "llms.txt": f"# C1-10P\n{bots.BASE}\n{bots.BASE}about/\n",
            "llms-full.txt": f"# C1-10P\n{bots.BASE}\n{bots.BASE}about/\n",
            "profile.json": json.dumps({"@type": "ProfilePage", "url": bots.BASE}),
            "robots.txt": "User-agent: *\nAllow: /\n",
            "humans.txt": "x",
            "foaf.rdf": "<x/>",
            "mastodon.opml": "<x/>",
            "sitemap.xml": '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
            f"<url><loc>{bots.BASE}</loc></url><url><loc>{bots.BASE}about/</loc></url></urlset>",
        } | changes.pop("files", {})
        if changes:
            site["index.html"] = page(**changes)
        with tempfile.TemporaryDirectory() as tmp:
            for name, text in site.items():
                if text is not None:
                    path = Path(tmp) / name
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_text(text, encoding="utf-8")
            return " | ".join(bots.check_build(Path(tmp)))

    def test_good_site_passes(self):
        self.assertEqual(self.problems(), "")
        self.assertEqual(self.problems(body=f"<p>{TEXT}</p><button hidden data-label='Copy'></button>"), "")

    def test_bad_pages(self):
        cases = {
            "hidden text": f"<p>{TEXT}</p><p hidden>It's his birthday.</p>",
            "almost no text": '<div id="app"></div>',
            "shows a button": f"<p>{TEXT}</p><button>Press</button>",
            "goes nowhere": f'<p>{TEXT}</p><a href="#">More</a>',
            "inline event": f'<p onclick="x()">{TEXT}</p>',
            "without alt": f'<p>{TEXT}</p><img src="about/index.html">',
            "missing page or file": f'<p>{TEXT}</p><a href="gone/">Gone</a>',
            "inline script": f"<p>{TEXT}</p><script>x()</script>",
            "JSON-LD": f'<p>{TEXT}</p><script type="application/ld+json">{{</script>',
            "exactly one h1": f"<h1>Two</h1><p>{TEXT}</p>",
            "bytes, over": f"<p>{TEXT * 1000}</p>",
        }
        for expected, body in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, self.problems(body=body))
        self.assertIn("text before its h1", self.problems(before="<aside>Card</aside>"))
        self.assertIn("stay away", self.problems(head='<meta name="robots" content="noindex">'))
        self.assertIn("meta refresh", self.problems(head='<meta http-equiv="refresh" content="0">'))

    def test_bad_site(self):
        self.assertIn("can't be reached", self.problems(links=""))
        self.assertIn("visible link to llms.txt", self.problems(links='<a href="about/">About</a>'))
        self.assertIn("missing public page", self.problems(files={"extra/index.html": page(links="")}))
        cases = {
            "doesn't mention": {"llms.txt": f"# C1-10P\n{bots.BASE}\n"},
            "turns away GPTBot": {"robots.txt": "User-agent: GPTBot\nDisallow: /\n"},
            "doesn't parse": {"foaf.rdf": "<x>"},
            "missing: humans.txt": {"humans.txt": None},
            "scripts add up": {"big.js": "x" * 40_000},
        }
        for expected, files in cases.items():
            with self.subTest(expected):
                self.assertIn(expected, self.problems(files=files))


if __name__ == "__main__":
    unittest.main()
