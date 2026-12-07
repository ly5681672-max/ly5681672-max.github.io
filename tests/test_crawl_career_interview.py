import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock
from scripts.crawl_career_interview import fetch_source, summarize, recover_lpec, LPEC_URL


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

    async def test_same_source_fallback(self):
        row = {"url": LPEC_URL, "success": False, "attempts": [{"error": "Timeout 45000ms", "status_code": None}]}
        reader = Mock(return_value="verified notice text")
        result_row = await recover_lpec(row, reader, AsyncMock())
        self.assertTrue(result_row["success"])
        self.assertFalse(result_row["browser_success"])
        self.assertEqual(result_row["state"], "FETCHED_STATIC_FALLBACK")
        self.assertEqual(result_row["fallback_attempts"], 1)
        reader.assert_called_once_with(LPEC_URL)

    async def test_no_fallback_for_denial(self):
        row = {"url": LPEC_URL, "success": False, "attempts": [{"error": "timeout", "status_code": 403}]}
        reader = Mock()
        self.assertFalse((await recover_lpec(row, reader))["success"])
        reader.assert_not_called()

    async def test_failed_fallback_preserves_failure(self):
        row = {"url": LPEC_URL, "success": False, "attempts": [{"error": "timeout", "status_code": None}]}
        reader = Mock(side_effect=ValueError("network unreachable"))
        result_row = await recover_lpec(row, reader, AsyncMock())
        self.assertFalse(result_row["success"])
        self.assertEqual(result_row["fallback_attempts"], 3)
        self.assertEqual(reader.call_count, 3)
        self.assertIn("network unreachable", result_row["fallback_error"])
