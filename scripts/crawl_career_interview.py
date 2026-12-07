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


# Only the repeatedly timing-out official notice is eligible for this same-URL fallback.
LPEC_URL = "https://lpec.sinopec.com/lpec/careers/bshgzz/A098006008Gone1.shtml"
LPEC_MARKERS = ("反应动力学", "化学反应工程", "博士后")


def fetch_lpec_static(url):
    """Reuse the existing official notice reader; honor robots and verify identity."""
    import re
    from urllib.error import HTTPError
    from urllib.request import Request, urlopen
    from urllib.robotparser import RobotFileParser
    from scripts.update_career_jobs import USER_AGENT, fetch_official_notice

    if url != LPEC_URL:
        raise ValueError("Fallback not configured for this source")
    robots_url = "https://lpec.sinopec.com/robots.txt"
    robot = RobotFileParser(robots_url)
    try:
        with urlopen(Request(robots_url, headers={"User-Agent": USER_AGENT}), timeout=15) as response:
            if urlparse(response.geturl()).hostname != "lpec.sinopec.com":
                raise ValueError("Unexpected robots redirect")
            raw = response.read(500001)
            if len(raw) > 500000:
                raise ValueError("Robots response too large")
            robot.parse(raw.decode("utf-8", errors="strict").splitlines())
    except HTTPError as exc:
        if exc.code not in (404, 410):
            raise
        robot.parse([])
    if not robot.can_fetch(USER_AGENT, url):
        raise PermissionError("Robots policy disallows fallback")
    final_url, heading, body = fetch_official_notice(url, {"official_domains": ["lpec.sinopec.com"]})
    if final_url.rstrip("/") != url.rstrip("/"):
        raise ValueError("Unexpected notice redirect")
    text = heading + " " + body
    normalized = re.sub(r"\s+", "", text)
    if len(normalized) < 100 or not all(marker in normalized for marker in LPEC_MARKERS):
        raise ValueError("Official notice identity markers missing")
    return text


async def recover_lpec(row, reader=fetch_lpec_static, sleep=asyncio.sleep):
    """Retry the same official notice after browser timeouts; never bypass denials."""
    if row["success"] or row["url"] != LPEC_URL:
        return row
    errors = " ".join(str(a.get("error") or "") for a in row["attempts"]).lower()
    if not errors or "timeout" not in errors:
        return row
    if any(a.get("status_code") in (401, 403, 404, 410, 429) for a in row["attempts"]):
        return row
    if any(x in errors for x in ("robots", "forbidden", "captcha", "access denied")):
        return row
    for attempt in range(3):
        try:
            body = await asyncio.to_thread(reader, row["url"])
            row.update(success=True, state="FETCHED_STATIC_FALLBACK",
                       method="official_notice_http", browser_success=False,
                       fallback_attempts=attempt + 1,
                       content_sha256=hashlib.sha256(body.encode()).hexdigest(),
                       text_length=len(body), error=None)
            row.pop("fallback_error", None)
            return row
        except Exception as exc:
            row["fallback_error"] = type(exc).__name__ + ": " + str(exc)[:400]
            row["fallback_attempts"] = attempt + 1
            if attempt < 2:
                await sleep(5 * (2 ** attempt))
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
            row = await fetch_source(crawler, url, config)
            report["sources"].append(await recover_lpec(row))
    report["summary"] = summarize(report["sources"])
    target = ROOT / "career-interview-crawl-report.json"
    target.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["summary"], ensure_ascii=False))
    for row in report["sources"]:
        print(json.dumps({"url": row["url"], "state": row["state"], "fallback_error": row.get("fallback_error")}, ensure_ascii=False))
    for row in report["sources"]:
        if not row["success"]:
            print(f"::warning::Source requires manual review: {row['url']}")
    if report["summary"]["state"] != "COMPLETE":
        raise SystemExit("Full source acceptance NOT passed; report and previous knowledge preserved")


if __name__ == "__main__":
    asyncio.run(main())
