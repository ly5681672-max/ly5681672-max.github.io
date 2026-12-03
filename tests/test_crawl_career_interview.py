import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock
from scripts.crawl_career_interview import fetch_source, summarize


def result(success=True, status=200, text="x"*150, error=None):
    return SimpleNamespace(success=success, status_code=status, markdown=text, error_message=error)


class CrawlTests(unittest.IsolatedAsyncioTestCase):
    async def test_success(self):
        crawler = SimpleNamespace(arun=AsyncMock(return_value=result()))
        row = await fetch_source(crawler, "https://example.org", None, AsyncMock())
        self.assertTrue(row["success"])
        self.assertEqual(len(row["attempts"]), 1)

    async def test_retry_timeout(self):
        crawler = SimpleNamespace(arun=AsyncMock(side_effect=[TimeoutError(), result()]))
        row = await fetch_source(crawler, "https://example.org", None, AsyncMock())
        self.assertTrue(row["success"])
        self.assertEqual(len(row["attempts"]), 2)

    async def test_access_denied_no_retry(self):
        crawler = SimpleNamespace(arun=AsyncMock(return_value=result(False, 403, "", "forbidden")))
        row = await fetch_source(crawler, "https://example.org", None, AsyncMock())
        self.assertFalse(row["success"])
        self.assertEqual(row["state"], "MANUAL_REVIEW_REQUIRED")
        self.assertEqual(crawler.arun.await_count, 1)

    async def test_short_body(self):
        crawler = SimpleNamespace(arun=AsyncMock(return_value=result(text="short")))
        row = await fetch_source(crawler, "https://example.org", None, AsyncMock())
        self.assertFalse(row["success"])
        self.assertEqual(crawler.arun.await_count, 2)

    def test_summary(self):
        self.assertEqual(summarize([{"success": True}, {"success": False}])["state"], "PARTIAL")
        self.assertEqual(summarize([{"success": False}])["state"], "FAILED")
        self.assertEqual(summarize([{"success": True}])["state"], "COMPLETE")
        self.assertEqual(summarize([])["state"], "FAILED")
