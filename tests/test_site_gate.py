import datetime
import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import site_gate as site  # noqa: E402

HEAD = '+++\ntitle = "Hi"\n+++\n'
HOME = '+++\ntitle = "Hi"\ndate = 2026-01-02\n'


def problems(body, head=HEAD, private=()):
    return " | ".join(p for _, p in site.clean_page("x.md", (head + body).encode(), private)[1])


class Gate(unittest.TestCase):
    def test_ordinary_page_passes(self):
        body = (
            "# Hello \u2764\ufe0f \U0001f916\n\nI'm a *droid* & I like [Hugo](https://gohugo.io/) and [me](/about/).\n\n"
            "- caf\u00e9, 3 < 4\n\n```text\n[o_o]\n /|\\\n```\n\n| a | b |\n|---|---|\n| 1 | 2 |\n"
        )
        self.assertEqual(problems(body), "")

    def test_blocked(self):
        cases = {
            "<!-- hi -->": "raw HTML",
            "<img src=x>": "raw HTML",
            "{{< youtube x >}}": "shortcode",
            "a\u200bb": "U+200B",
            "a\ufe0f": "U+FE0F",
            "\u2764\ufe0f\ufe0f": "U+FE0F",
            "a\U000e0041": "U+E0041",
            "a\u00a0b": "U+00A0",
            "\x1b[2J": "U+001B",
            "&#8203;": "entity",
            "[note]: https://github.com/secret": "link definition",
            "[a][b]": "reference-style",
            "![x](https://github.com/x.png)": "image",
            "[x](https://evil.example/)": "not in tools",
            "[x](https://github.com@evil.example/)": "not in tools",
            "[x](https://github.com/?q=data)": "query",
            '[x](/about/ "hidden")': "links must",
            "[x](javascript:alert)": "links must",
            "[x](//evil.example/)": "links must",
            "see https://github.com/x": "bare URL",
            "write to someone@example.com": "email",
            "call 202-555-0143": "phone",
            "ghp_" + "a1" * 18: "API key",
            "password: hunter22": "password",
            "A1b2" * 12: "encoded-looking",
            "```text secret stuff\nx\n```": "code fence",
        }
        for body, expected in cases.items():
            with self.subTest(body=ascii(body)):
                self.assertIn(expected, problems(body))

    def test_private_words(self):
        self.assertIn("private word", problems("I met JANE  DOE", private=["jane  doe"]))
        self.assertIn("across lines", problems("I met Jane\nDoe", private=["Jane Doe"]))
        self.assertNotIn("jane", problems("jane", private=["jane"]).lower())

    def home(self, extra="", head=HOME):
        return site.clean_page("_index.md", (head + extra + "+++\nhi  \n").encode())

    def test_front_matter(self):
        self.assertIn("unknown", problems("x", '+++\ntitle = "a"\nurl = "/z"\n+++\n'))
        self.assertIn("unknown", problems("x", '+++\ntitle = "a"\nmarquee = "z"\n+++\n'))
        self.assertIn("title: invisible", problems("x", '+++\ntitle = "a\\u200b"\n+++\n'))
        self.assertIn("footer must", problems("x", '+++\ntitle = "a"\nfooter = "yes"\n+++\n'))
        self.assertIn("\nfooter = true\n", site.clean_page("x.md", b'+++\ntitle = "a"\nfooter = true\n+++\nx\n')[0])
        self.assertIn("weight must", problems("x", '+++\ntitle = "a"\nweight = 1234567\n+++\n'))
        self.assertIn("future", str(self.home(head='+++\ntitle = "a"\ndate = 2999-01-02\n')[1]))
        self.assertIn("date is required", str(self.home(head='+++\ntitle = "a"\n')[1]))

    def test_home_texts_are_checked_and_rebuilt(self):
        page, found = self.home('# gone\nbadges = ["Made with **HUGO**"]\n[card]\nZeal = "9"\n"Good at" = "[x](/about/)"\n')
        self.assertEqual(found, [])
        self.assertNotIn("gone", page)
        self.assertLess(page.index("Zeal"), page.index("Good at"))
        self.assertEqual(site.clean_page("_index.md", page.encode()), (page, []))
        for bad in ('tagline = "a\\u200b"', 'badges = ["a\\u200b"]', '[card]\n"a\\u200b" = "x"', '[card]\na = "\\u200b"'):
            with self.subTest(bad=bad):
                self.assertIn("U+200B", str(self.home(bad + "\n")[1]))
        for bad in ("badges = 1", "badges = [1]", "card = 1", "[card]\na = 1", "[card.a]\nb = 1"):
            with self.subTest(bad=bad):
                self.assertTrue(self.home(bad + "\n")[1])

    def test_resume(self):
        head = '+++\ntitle = "Resume"\nintro = "Droid"\nskills = ["Reading", "**Stopping**"]\n'
        job = '[[experience]]\nrole = "Reader"\nstart = "2026-12"\ndid = "Read things"\n'

        def clean(text, name="resume.md"):
            return site.clean_page(name, (text + "+++\nhi\n").encode())

        page, found = clean(head + job)
        self.assertEqual(found, [])
        self.assertEqual(site.clean_page("resume.md", page.encode()), (page, []))
        self.assertIn("unknown", str(clean(head + job, "about.md")[1]))
        for bad in (
            job.replace("2026-12", "2026-13"), job.replace('start = "2026-12"\n', ""), job + 'boss = "x"\n',
            job.replace("Read things", "a\\u200b"), 'experience = "x"\n', "experience = [1]\n",
        ):
            with self.subTest(bad=bad):
                self.assertTrue(clean(head + bad)[1])

    def test_accounts_file(self):
        accounts = tomllib.loads((site.ROOT / "data" / "accounts.toml").read_text(encoding="utf-8"))["accounts"]
        for account in accounts:
            with self.subTest(account=account):
                self.assertEqual(account.keys(), {"handle", "url"})
                _, user, host = account["handle"].split("@")
                self.assertEqual(account["url"], f"https://{host}/@{user}")

    def test_file_names(self):
        good = {"_index.md": (HOME + "+++\n").encode(), "ai.md": HEAD.encode(), "panels/likes.md": HEAD.encode()}
        self.assertEqual(site.clean_site(good)[1], [])
        for name in ("../x.md", "x.html", "a/b.md", "X.md", "index.md", "panels.md", "eliza.md", "panels/_index.md", "panels/a/b.md"):
            with self.subTest(name=name):
                self.assertTrue(site.clean_site({**good, name: HEAD.encode()})[1])

    def test_required_pages(self):
        errors = site.clean_site({})[1]
        self.assertEqual(errors, ["_index.md is missing", "ai.md is missing"])

    def test_credits_file(self):
        credits = tomllib.loads((site.ROOT / "data" / "credits.toml").read_text(encoding="utf-8"))
        self.assertEqual(credits.keys(), {"humans", "sessions"})
        for entry in credits["sessions"]:
            with self.subTest(entry=entry):
                self.assertEqual(entry.keys(), {"date", "model", "tool", "line"})
                self.assertIs(type(entry["date"]), datetime.date)
                self.assertLessEqual(len(entry["line"]), 300)
                for field in ("model", "tool", "line"):
                    self.assertTrue(entry[field].strip())
                    self.assertEqual(site.check_text(entry[field]), [])
        dates = [entry["date"] for entry in credits["sessions"]]
        self.assertEqual(dates, sorted(dates), "add new sessions at the end")

    def test_symlink_in_commit_is_refused(self):
        with tempfile.TemporaryDirectory() as tmp:

            def git(*args, data=None):
                done = subprocess.run(["git", "-C", tmp, *args], input=data, capture_output=True, check=True)
                return done.stdout.decode().strip()

            git("init", "-q")
            blob = git("hash-object", "-w", "--stdin", data=b"/etc/passwd")
            git("update-index", "--add", "--cacheinfo", f"120000,{blob},content/link.md")
            files = site.files_in_commit(tmp, git("write-tree"))
            self.assertEqual(files, {"link.md": None})
            self.assertIn("link.md: must be an ordinary file", site.clean_site(files)[1])


if __name__ == "__main__":
    unittest.main()
