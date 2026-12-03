"""Collect public source evidence; never publish crawled text as interview questions."""
import asyncio
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data/career_interview.json"

async def main():
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
    data = json.loads(DATA.read_text(encoding="utf-8"))
    urls = sorted({s["url"] for item in data["items"] for s in item["sources"]})
    report = {"checked_at": datetime.now(timezone.utc).isoformat(), "sources": []}
    config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, check_robots_txt=True, page_timeout=45000)
    async with AsyncWebCrawler(config=BrowserConfig(headless=True)) as crawler:
        for url in urls:
            if urlparse(url).scheme != "https":
                raise ValueError("HTTPS sources only")
            row = {"url": url}
            try:
                result = await asyncio.wait_for(crawler.arun(url=url, config=config), timeout=70)
                markdown = result.markdown
                body = markdown if isinstance(markdown, str) else getattr(markdown, "raw_markdown", "")
                body = body or ""
                row.update(success=bool(result.success and len(body.strip()) >= 100),
                           status_code=result.status_code,
                           content_sha256=hashlib.sha256(body.encode()).hexdigest(),
                           text_length=len(body),
                           error=result.error_message if not result.success else None)
            except (Exception,) as exc:
                row.update(success=False, error=str(exc)[:400])
            report["sources"].append(row)
    target = ROOT / "career-interview-crawl-report.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if not all(row["success"] for row in report["sources"]):
        raise SystemExit("One or more sources require review; report preserved")

if __name__ == "__main__":
    asyncio.run(main())
