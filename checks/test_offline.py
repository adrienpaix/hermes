"""Run from the repository root with python3 -I checks/test_offline.py."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]

from html.parser import HTMLParser


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.feed((ROOT / path).read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class Navigation(unittest.TestCase):
    def test_homepage_language(self):
        tags = Page("index.html").tags
        self.assertEqual([a.get("lang") for t, a in tags if t == "html"], ["fr"])

    def test_privacy_link(self):
        page = Page("index.html")
        self.assertIn(("a", "privacy.html"), [(t, a.get("href")) for t, a in page.tags])
        self.assertTrue((ROOT / "privacy.html").is_file())

    def test_privacy_page(self):
        tags = Page("privacy.html").tags
        self.assertEqual([a.get("lang") for t, a in tags if t == "html"], ["fr"])
        self.assertEqual(sum(t == "h1" for t, _ in tags), 1)
        self.assertFalse(any(t in {"form", "iframe", "script"} for t, _ in tags))
        self.assertTrue(any(a.get("href") == "https://myaccount.google.com/permissions"
                            for t, a in tags if t == "a"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
