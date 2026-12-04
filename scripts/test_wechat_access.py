"""Isolated WeChat article access benchmark: DeepSeek Search, DeepSeek Fetch, and Crawl4AI."""
import asyncio
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

URL = "https://mp.weixin.qq.com/s/VokmCM2LC5ceUNuQPEgklQ"
EXPECTED_TITLE = "新央企成立 - 中国特种化工集团有限公司"
OUT = Path("wechat-access-test-report.json")


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest() if text else None


def normalize_title(text):
    return re.sub(r"[^\\w\\u4e00-\\u9fff]", "", text or "").casefold()


def publish_date(text):
    patterns = [
        r"20\d{2}[-年/.]\d{1,2}[-月/.]\d{1,2}",
        r"20\d{2}年\d{1,2}月\d{1,2}日",
    ]
    for pattern in patterns:
        match = re.search(pattern, text or "")
        if match:
            return match.group(0)
    return None


def main():
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY is missing in GitHub Actions secrets")

    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    report = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "target_url": URL,
        "tests": {},
        "acceptance": {},
        "security": "API key is never written to the report or logs",
    }

    # 1) Search: test whether DeepSeek's search index can discover this exact WeChat article.
    search_queries = [
        "site:mp.weixin.qq.com/s VokmCM2LC5ceUNuQPEgklQ",
        '"VokmCM2LC5ceUNuQPEgklQ"',
    ]
    search_rows = []
    for query in search_queries:
        try:
            resp = requests.post(
                "https://api.deepseek.com/v1/tools/search",
                headers=headers,
                json={"query": query, "count": 10, "need_content": True},
                timeout=60,
            )
            item = {"query": query, "http_status": resp.status_code}
            if resp.ok:
                payload = resp.json()
                results = payload.get("results", [])
                item["result_count"] = len(results)
                item["results"] = [
                    {
                        "title": x.get("title"),
                        "url": x.get("url"),
                        "date": x.get("date"),
                        "authority": x.get("authority"),
                        "content_length": len(x.get("content") or ""),
                        "content_sha256": digest(x.get("content") or ""),
                        "content_excerpt": (x.get("content") or x.get("summary") or "")[:1200],
                    }
                    for x in results
                ]
            else:
                item["error"] = resp.text[:1000]
            search_rows.append(item)
        except requests.RequestException as exc:
            search_rows.append({"query": query, "error": f"{type(exc).__name__}: {str(exc)[:500]}"})
    report["tests"]["deepseek_search"] = search_rows

    # 2) Fetch: direct URL retrieval, independent from search indexing.
    try:
        resp = requests.post(
            "https://api.deepseek.com/v1/tools/fetch",
            headers=headers,
            json={"url": URL},
            timeout=90,
        )
        item = {"http_status": resp.status_code}
        if resp.ok:
            payload = resp.json()
            content = payload.get("content") or ""
            item.update({
                "response_keys": sorted(payload.keys()),
                "requested_url": URL,
                "returned_url": payload.get("url") or payload.get("source_url") or payload.get("final_url") or payload.get("canonical_url"),
                "title": payload.get("title"),
                "content_length": len(content),
                "content_sha256": digest(content),
                "publish_date_detected": publish_date(content),
                "content_excerpt": content[:5000],
                "body_extracted": len(content.strip()) >= 300,
            })
        else:
            item["error"] = resp.text[:1500]
        report["tests"]["deepseek_fetch"] = item
    except requests.RequestException as exc:
        report["tests"]["deepseek_fetch"] = {"error": f"{type(exc).__name__}: {str(exc)[:500]}"}

    # 3) Crawl4AI: same URL, same GitHub Actions network, robots check enabled.
    async def crawl():
        from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
        config = CrawlerRunConfig(
            cache_mode=CacheMode.BYPASS,
            check_robots_txt=True,
            page_timeout=45000,
        )
        async with AsyncWebCrawler(config=BrowserConfig(headless=True)) as crawler:
            result = await asyncio.wait_for(crawler.arun(url=URL, config=config), timeout=70)
            markdown = result.markdown
            body = markdown if isinstance(markdown, str) else getattr(markdown, "raw_markdown", "")
            body = body or ""
            return {
                "success": bool(result.success),
                "http_status": result.status_code,
                "final_url": getattr(result, "redirected_url", None) or getattr(result, "url", URL),
                "error": result.error_message,
                "content_length": len(body),
                "content_sha256": digest(body),
                "publish_date_detected": publish_date(body),
                "content_excerpt": body[:5000],
                "body_extracted": bool(result.success and len(body.strip()) >= 300),
            }

    try:
        report["tests"]["crawl4ai"] = asyncio.run(crawl())
    except Exception as exc:
        report["tests"]["crawl4ai"] = {"success": False, "error": f"{type(exc).__name__}: {str(exc)[:1000]}"}

    search_found = any(
        "mp.weixin.qq.com" in (r.get("url") or "") and "VokmCM2LC5ceUNuQPEgklQ" in (r.get("url") or "")
        for row in search_rows for r in row.get("results", [])
    )
    fetch = report["tests"]["deepseek_fetch"]
    crawl_result = report["tests"]["crawl4ai"]
    returned_url = fetch.get("returned_url") or ""
    fetch_identity_verified = ("VokmCM2LC5ceUNuQPEgklQ" in returned_url) or (normalize_title(fetch.get("title")) == normalize_title(EXPECTED_TITLE))
    crawl_identity_verified = "VokmCM2LC5ceUNuQPEgklQ" in (crawl_result.get("final_url") or "")
    fetch_pass = bool(fetch.get("body_extracted")) and fetch_identity_verified
    crawl_pass = bool(crawl_result.get("body_extracted")) and crawl_identity_verified
    report["acceptance"] = {
        "deepseek_search_found_exact_article": search_found,
        "deepseek_fetch_extracted_body": bool(fetch.get("body_extracted")),
        "expected_title": EXPECTED_TITLE,
        "deepseek_fetch_title_matches_confirmed_article": normalize_title(fetch.get("title")) == normalize_title(EXPECTED_TITLE),
        "deepseek_fetch_identity_verified": fetch_identity_verified,
        "deepseek_fetch_pass": fetch_pass,
        "crawl4ai_extracted_body": bool(crawl_result.get("body_extracted")),
        "crawl4ai_identity_verified": crawl_identity_verified,
        "crawl4ai_pass": crawl_pass,
        "at_least_one_method_extracted_body": bool(fetch.get("body_extracted") or crawl_result.get("body_extracted")),
        "article_identity_verified": bool(fetch_pass or crawl_pass or search_found),
        "title_extracted": bool(fetch.get("title") or crawl_result.get("body_extracted")),
        "publish_date_extracted": bool(fetch.get("publish_date_detected") or crawl_result.get("publish_date_detected")),
        "final_acceptance": "PASS" if (fetch_pass or crawl_pass) else "UNVERIFIED",
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "checked_at": report["checked_at"],
        "acceptance": report["acceptance"],
        "deepseek_search": [{"status": x.get("http_status"), "count": x.get("result_count"), "error": x.get("error")} for x in search_rows],
        "deepseek_fetch": {k: v for k, v in fetch.items() if k != "content_excerpt"},
        "crawl4ai": {k: v for k, v in crawl_result.items() if k != "content_excerpt"},
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
