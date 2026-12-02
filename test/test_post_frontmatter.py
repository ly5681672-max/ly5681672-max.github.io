"""Regression tests for automatic Jekyll post front matter."""

import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from ensure_post_frontmatter import insert_frontmatter


class PostFrontmatterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.post_dir = Path(self.tmp.name) / "_posts"
        self.post_dir.mkdir()
        self.now = datetime(2026, 12, 2, 16, 13, 0, tzinfo=ZoneInfo("Asia/Shanghai"))

    def post(self, name, content):
        path = self.post_dir / name
        path.write_text(content, encoding="utf-8")
        return path

    def test_add_header_to_new_post_and_preserve_body(self):
        body = "正文\n公式：\\frac{1}{x}\n"
        path = self.post("2026-12-02-SISSO-02-knowledge-points.md", body)
        self.assertTrue(insert_frontmatter(path, self.now))
        text = path.read_text(encoding="utf-8")
        self.assertIn('title: "SISSO-02-knowledge-points"', text)
        self.assertIn("date: 2026-12-02 16:13:00 +0800", text)
        self.assertTrue(text.endswith(body))

    def test_update_existing_stale_title_and_date(self):
        body = "\n正文内容\n"
        old = ('---\nlayout: post\ntitle: "2026-12-1-catmap-10-knowledge-points"\n'
               'date: 2026-12-01 10:59:53 +0800\n---\n' + body)
        path = self.post("2026-12-2-SISSO-02-knowledge-points.md", old)
        self.assertTrue(insert_frontmatter(path, self.now))
        result = path.read_text(encoding="utf-8")
        self.assertIn('title: "SISSO-02-knowledge-points"', result)
        self.assertIn("date: 2026-12-02 10:59:53 +0800", result)
        self.assertEqual(result.count("---"), 2)
        self.assertTrue(result.endswith(body))

    def test_idempotent_after_synchronization(self):
        path = self.post(
            "2026-12-2-SISSO-02-knowledge-points.md",
            '---\nlayout: post\ntitle: "old"\ndate: 2026-12-01 10:59:53 +0800\n---\nBody\n',
        )
        self.assertTrue(insert_frontmatter(path, self.now))
        first = path.read_bytes()
        self.assertFalse(insert_frontmatter(path, self.now))
        self.assertEqual(path.read_bytes(), first)

    def test_preserve_custom_yaml_fields(self):
        path = self.post(
            "2026-12-2-SISSO-02-knowledge-points.md",
            '---\nlayout: post\ncategories: [research]\ntitle: "old"\n'
            'date: 2026-12-01 10:59:53 +0800\npermalink: /custom/\n---\nBody\n',
        )
        self.assertTrue(insert_frontmatter(path, self.now))
        result = path.read_text(encoding="utf-8")
        self.assertIn("categories: [research]", result)
        self.assertIn("permalink: /custom/", result)
        self.assertIn('title: "SISSO-02-knowledge-points"', result)

    def test_malformed_existing_frontmatter_fails_without_modification(self):
        source = "---\ntitle: broken\n"
        path = self.post("2026-12-02-broken.md", source)
        with self.assertRaises(ValueError):
            insert_frontmatter(path, self.now)
        self.assertEqual(path.read_text(encoding="utf-8"), source)

    def test_crlf_body_is_preserved(self):
        body = "正文第一行\r\n正文第二行\r\n"
        path = self.post("2026-12-02-crlf.md", body)
        self.assertTrue(insert_frontmatter(path, self.now))
        self.assertTrue(path.read_bytes().endswith(body.encode("utf-8")))


if __name__ == "__main__":
    unittest.main()
