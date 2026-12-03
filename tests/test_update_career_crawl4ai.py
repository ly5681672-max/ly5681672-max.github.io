"""Offline transport regression tests, plus existing recruitment gate tests."""
import asyncio
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import career_crawl4ai as mod


class CrawlTransportTests(TestCase):
    def test_allowlist(self):
        for url in ("http://job.sinopec.com/a", "https://job.sinopec.com.evil.org/a",
                    "https://user@job.sinopec.com/a", "https://job.sinopec.com:8443/a"):
            self.assertFalse(mod.allowed(url, ["sinopec.com"]))
        self.assertTrue(mod.allowed("https://job.sinopec.com/a", ["sinopec.com"]))

    def test_rendered_html_and_fail_closed(self):
        url = "https://job.sinopec.com/test"
        runner = MagicMock()
        runner.arun = AsyncMock()
        ctx = MagicMock()
        ctx.__aenter__ = AsyncMock(return_value=runner)
        ctx.__aexit__ = AsyncMock(return_value=False)
        sdk = SimpleNamespace(AsyncWebCrawler=MagicMock(return_value=ctx),
                              BrowserConfig=MagicMock(), CrawlerRunConfig=MagicMock(),
                              CacheMode=SimpleNamespace(BYPASS="bypass"))
        with patch.dict(sys.modules, {"crawl4ai": sdk}):
            for success, code, final, valid in (
                (True, 200, url, True),
                (False, 200, url, False),
                (True, 403, url, False),
                (True, 200, "https://other.example/test", False),
            ):
                runner.arun.return_value = SimpleNamespace(success=success, status_code=code,
                    redirected_url=final, url=url, html="<h1>招聘公告</h1>")
                if valid:
                    self.assertEqual(asyncio.run(mod._crawl(url, ["sinopec.com"])),
                                     (url, "<h1>招聘公告</h1>"))
                else:
                    with self.assertRaises(ValueError):
                        asyncio.run(mod._crawl(url, ["sinopec.com"]))
            self.assertTrue(sdk.CrawlerRunConfig.call_args.kwargs["check_robots_txt"])
