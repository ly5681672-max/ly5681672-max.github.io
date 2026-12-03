"""Fetch public evidence; preserve verified knowledge on source failures."""
import asyncio
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data/career_interview.json"


async def fetch_source(crawler, url, config, sleep=asyncio.sleep, include_evidence=False):
    row = {"url": url, "success": False, "attempts": []}
    for attempt in range(2):
        status = None
        try:
            result = await asyncio.wait_for(crawler.arun(url=url, config=config), timeout=70)
            status = result.status_code
            markdown = result.markdown
            body = markdown if isinstance(markdown, str) else getattr(markdown, "raw_markdown", "")
            body = body or ""
            success = bool(result.success and (status is None or 200 <= status < 300) and len(body.strip()) >= 100)
            error = None if success else (result.error_message or "HTTP error or insufficient extracted text")
            row["attempts"].append({"status_code": status, "error": error})
            if success:
                row.update(success=True, state="FETCHED", status_code=status,
                           content_sha256=hashlib.sha256(body.encode()).hexdigest(), text_length=len(body), error=None)
                if include_evidence:
                    row["markdown"] = body
                    row["internal_links"] = (getattr(result, "links", None) or {}).get("internal", [])
                    row["final_url"] = getattr(result, "redirected_url", None) or getattr(result, "url", url)
                return row
            row.update(status_code=status, error=error)
            if status in (401, 403, 404, 410, 429) or any(x in str(error).lower() for x in ("robots", "forbidden", "captcha", "access denied")):
                break
        except (TimeoutError, OSError) as exc:
            row["attempts"].append({"status_code": status, "error": type(exc).__name__ + ": " + str(exc)[:400]})
            row.update(status_code=status, error=row["attempts"][-1]["error"])
        if attempt == 0:
            await sleep(3)
    row["state"] = "MANUAL_REVIEW_REQUIRED"
    return row


def summarize(rows):
    successful = sum(row["success"] for row in rows)
    return {"total": len(rows), "successful": successful, "failed": len(rows) - successful,
            "state": "FAILED" if not successful else ("PARTIAL" if successful < len(rows) else "COMPLETE")}


async def main():
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
    data = json.loads(DATA.read_text(encoding="utf-8"))
    urls = sorted({s["url"] for item in data["items"] for s in item["sources"]})
    if not urls or any(urlparse(url).scheme != "https" or not urlparse(url).netloc for url in urls):
        raise ValueError("Nonempty HTTPS source list required")
    report = {"checked_at": datetime.now(timezone.utc).isoformat(), "sources": []}
    config = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, check_robots_txt=True, page_timeout=45000)
    async with AsyncWebCrawler(config=BrowserConfig(headless=True)) as crawler:
        for url in urls:
            report["sources"].append(await fetch_source(crawler, url, config))
    report["summary"] = summarize(report["sources"])
    target = ROOT / "career-interview-crawl-report.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False))
    for row in report["sources"]:
        if not row["success"]:
            print(f"::warning::Source requires manual review: {row['url']}")
    if report["summary"]["state"] != "COMPLETE":
        raise SystemExit("Full source acceptance NOT passed; report and previous knowledge preserved")


if __name__ == "__main__":
    asyncio.run(main())
