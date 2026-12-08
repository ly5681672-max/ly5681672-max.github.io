"""Multi-article WeChat access benchmark using DeepSeek Search/Fetch and Crawl4AI."""
import asyncio
import hashlib
import json
import os
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests
from career_api_budget import Budget

BUDGET = None

CONTROL_URL = "https://mp.weixin.qq.com/s/VokmCM2LC5ceUNuQPEgklQ"
CONTROL_TITLE = "新央企成立 - 中国特种化工集团有限公司"
SEARCH_QUERIES = [
    "site:mp.weixin.qq.com/s 广州 深圳 央企 国企 研究院 博士 招聘 正式岗 研发",
    "site:mp.weixin.qq.com/s 广东 国资委 研究院 博士 催化 化工 新材料 招聘",
    "site:mp.weixin.qq.com/s 广州 深圳 催化剂 研发工程师 博士 招聘",
    "site:mp.weixin.qq.com/s 东莞 惠州 佛山 研究院 新材料 研发 博士招聘",
    "site:mp.weixin.qq.com/s 广州 深圳 AI4S 计算材料 计算化学 DFT 招聘 博士",
]
MAX_DISCOVERED_ARTICLES = 8
MAX_CRAWL4AI_ARTICLES = 3
OUT = Path("wechat-access-test-report.json")


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest() if text else None


def normalize_title(text):
    return re.sub(r"[^\w\u4e00-\u9fff]", "", text or "").casefold()


def explicit_publish_date(text):
    # Do not mistake application deadlines, event dates, or historical dates
    # mentioned in article body for the article's publication date.
    patterns = [
        r"(?:发布时间|发布日期|发布于|文章发布(?:时间)?|推送时间)\\s*[:：]?\\s*(20\\d{2}[年./-]\\d{1,2}[月./-]\\d{1,2}日?)",
        r"(20\\d{2}[年./-]\\d{1,2}[月./-]\\d{1,2}日?)\\s*(?:发布|推送)",
    ]
    for pattern in patterns:
        match = re.search(pattern, text or "")
        if match:
            return match.group(1)
    return None

def is_wechat_article(url):
    try:
        parsed = urlparse(url or "")
        return parsed.scheme in ("http", "https") and parsed.netloc.lower() in {
            "mp.weixin.qq.com", "weixin.qq.com"
        } and (parsed.path.startswith("/s/") or parsed.path.startswith("/s"))
    except ValueError:
        return False


def post_json(url, headers, payload, timeout):
    return BUDGET.request(requests.post, url.rsplit('/', 1)[-1], url, headers=headers, json=payload, timeout=timeout)


def fetch_article(url, headers, expected_title=None):
    try:
        resp = post_json(
            "https://api.deepseek.com/v1/tools/fetch",
            headers,
            {"url": url},
            90,
        )
        item = {"requested_url": url, "http_status": resp.status_code}
        if not resp.ok:
            item["error"] = resp.text[:1200]
            return item
        payload = resp.json()
        content = payload.get("content") or ""
        title = payload.get("title") or ""
        title_match = bool(expected_title) and normalize_title(title) == normalize_title(expected_title)
        item.update({
            "response_keys": sorted(payload.keys()),
            "returned_url": payload.get("url") or payload.get("source_url") or payload.get("final_url") or payload.get("canonical_url"),
            "title": title,
            "expected_search_title": expected_title,
            "title_matches_search_result": title_match,
            "content_length": len(content),
            "content_sha256": digest(content),
            "explicit_publish_date_detected": explicit_publish_date(content),
            "content_excerpt": content[:3000],
            "body_extracted": len(content.strip()) >= 300,
            "identity_verified": title_match or (url == CONTROL_URL and normalize_title(title) == normalize_title(CONTROL_TITLE)),
        })
        return item
    except requests.RequestException as exc:
        return {"requested_url": url, "error": f"{type(exc).__name__}: {str(exc)[:500]}"}
    except (ValueError, TypeError) as exc:
        return {"requested_url": url, "error": f"Invalid API response: {type(exc).__name__}: {str(exc)[:500]}"}


async def crawl_articles(urls):
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode

    results = []
    config = CrawlerRunConfig(
        cache_mode=CacheMode.BYPASS,
        check_robots_txt=True,
        page_timeout=20000,
    )
    async with AsyncWebCrawler(config=BrowserConfig(headless=True)) as crawler:
        for url in urls:
            try:
                result = await asyncio.wait_for(crawler.arun(url=url, config=config), timeout=30)
                markdown = result.markdown
                body = markdown if isinstance(markdown, str) else getattr(markdown, "raw_markdown", "")
                body = body or ""
                results.append({
                    "requested_url": url,
                    "success": bool(result.success),
                    "http_status": result.status_code,
                    "final_url": getattr(result, "redirected_url", None) or getattr(result, "url", url),
                    "error": result.error_message,
                    "content_length": len(body),
                    "content_sha256": digest(body),
                    "explicit_publish_date_detected": explicit_publish_date(body),
                    "content_excerpt": body[:2000],
                    "body_extracted": bool(result.success and len(body.strip()) >= 300),
                })
            except Exception as exc:
                results.append({"requested_url": url, "success": False, "error": f"{type(exc).__name__}: {str(exc)[:700]}"})
    return results


def main():
    global BUDGET
    BUDGET = Budget()
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY is missing in GitHub Actions secrets")

    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    report = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "control_article": {"url": CONTROL_URL, "confirmed_title": CONTROL_TITLE},
        "search_queries": SEARCH_QUERIES,
        "tests": {},
        "security": "API key is never written to the report or logs",
    }

    # Search five recruitment domains and collect distinct public WeChat article URLs.
    search_rows = []
    candidate_pool = {}
    for query in SEARCH_QUERIES:
        try:
            resp = post_json(
                "https://api.deepseek.com/v1/tools/search",
                headers,
                {"query": query, "count": 10, "need_content": True},
                60,
            )
            row = {"query": query, "http_status": resp.status_code}
            if resp.ok:
                payload = resp.json()
                results = payload.get("results", [])
                row["result_count"] = len(results)
                row["results"] = []
                for result in results:
                    url = result.get("url") or ""
                    title = result.get("title") or ""
                    row["results"].append({
                        "title": title,
                        "url": url,
                        "date": result.get("date"),
                        "authority": result.get("authority"),
                        "content_length": len(result.get("content") or ""),
                        "content_excerpt": (result.get("content") or result.get("summary") or "")[:800],
                    })
                    if is_wechat_article(url) and url != CONTROL_URL:
                        canonical_url = url.replace("http://mp.weixin.qq.com/", "https://mp.weixin.qq.com/")
                        existing = candidate_pool.get(canonical_url)
                        candidate = {"url": canonical_url, "search_title": title, "search_date": result.get("date"), "query": query}
                        if existing is None or len(title) > len(existing.get("search_title", "")):
                            candidate_pool[canonical_url] = candidate
            else:
                row["error"] = resp.text[:1000]
            search_rows.append(row)
        except requests.RequestException as exc:
            search_rows.append({"query": query, "error": f"{type(exc).__name__}: {str(exc)[:500]}"})
    report["tests"]["deepseek_search"] = search_rows

    # Query-style __biz/mid URLs returned WeChat's 65-character verification page
    # in the first benchmark. Keep them in the search evidence, but only fetch
    # canonical /s/<hash> article URLs in this success-rate experiment.
    canonical_candidates = [
        item for item in candidate_pool.values()
        if re.fullmatch(r"/s/[A-Za-z0-9_-]+", urlparse(item.get("url") or "").path)
    ]
    report["search_diagnostics"] = {
        "unique_wechat_urls": len(candidate_pool),
        "canonical_hash_urls": len(canonical_candidates),
        "query_parameter_urls_skipped": len(candidate_pool) - len(canonical_candidates),
        "selection_rule": "Fetch only canonical /s/<hash> URLs; query-parameter URLs retained in search evidence but excluded from this retrieval-rate sample",
    }

    # Prefer canonical /s/<hash> URLs, job-relevant titles, and newer indexed posts.
    relevance_terms = ("招聘", "诚聘", "人才", "研发", "研究院", "催化剂", "材料", "化工", "计算", "人工智能", "博士")
    candidates = canonical_candidates
    def candidate_score(item):
        title = item.get("search_title") or ""
        url = item.get("url") or ""
        clean_slug = bool(re.fullmatch(r"/s/[A-Za-z0-9_-]+", urlparse(url).path))
        relevance = sum(term in title for term in relevance_terms)
        employment = any(term in title for term in ("招聘", "诚聘", "人才招聘", "招聘启事", "招聘公告"))
        date = item.get("search_date") or ""
        return (int(clean_slug), int(employment), relevance, date)
    candidates.sort(key=candidate_score, reverse=True)
    candidates = candidates[:MAX_DISCOVERED_ARTICLES]
    report["discovered_articles"] = candidates

    # Fetch the user-confirmed control article and up to five independently discovered articles.
    articles_to_fetch = [{"url": CONTROL_URL, "search_title": CONTROL_TITLE, "is_control": True}] + [
        {**candidate, "is_control": False} for candidate in candidates
    ]
    fetch_results = []
    for article in articles_to_fetch:
        fetched = fetch_article(article["url"], headers, article.get("search_title"))
        fetched["is_control"] = article["is_control"]
        fetched["search_query"] = article.get("query")
        fetched["search_date"] = article.get("search_date")
        fetch_results.append(fetched)
    report["tests"]["deepseek_fetch"] = fetch_results
    # Explicit user-supplied UPC public page probes, independent of WeChat metrics.
    upc_probes = [
        fetch_article(url, headers) for url in (
            "https://app.upc.edu.cn/wap/material?id=35868",
            "https://career.upc.edu.cn/career/zpxx/zpxx",
        )
    ]
    report["tests"]["upc_direct_fetch"] = upc_probes
    print(json.dumps({"upc_direct_fetch": [
        {k: v for k, v in row.items() if k != "content_excerpt"}
        for row in upc_probes
    ]}, ensure_ascii=False, indent=2))


    # Crawl4AI remains robots-aware; test the control and at most two discovered pages.
    crawl_urls = [x["url"] for x in articles_to_fetch[:1 + MAX_CRAWL4AI_ARTICLES]]
    if os.environ.get("WECHAT_SKIP_CRAWL4AI", "").strip().lower() in {"1", "true", "yes"}:
        report["tests"]["crawl4ai"] = []
        report["crawl4ai_skipped_reason"] = "Repeated prior tests returned robots.txt 403; this run isolates DeepSeek Search/Fetch retrieval."
    else:
        try:
            report["tests"]["crawl4ai"] = asyncio.run(crawl_articles(crawl_urls))
        except Exception as exc:
            report["tests"]["crawl4ai"] = [{"error": f"{type(exc).__name__}: {str(exc)[:1000]}"}]

    control_fetch = fetch_results[0] if fetch_results else {}
    discovered_fetches = fetch_results[1:]
    verified_discovered = [x for x in discovered_fetches if x.get("body_extracted") and x.get("identity_verified")]
    crawl_body_count = sum(bool(x.get("body_extracted")) for x in report["tests"]["crawl4ai"])
    report["acceptance"] = {
        "control_article_body_extracted": bool(control_fetch.get("body_extracted")),
        "control_article_title_matches_user_confirmation": bool(control_fetch.get("identity_verified")),
        "search_queries_returned_results": sum(bool(x.get("result_count")) for x in search_rows),
        "unique_wechat_articles_discovered": len(candidates),
        "discovered_articles_fetched": len(discovered_fetches),
        "discovered_articles_with_verified_body": len(verified_discovered),
        "crawl4ai_articles_with_body": crawl_body_count,
        "multi_article_test_pass": len(verified_discovered) >= 2,
        "final_acceptance": "PASS" if len(verified_discovered) >= 2 else "PARTIAL" if control_fetch.get("body_extracted") else "FAILED",
    }
    report["api_usage"] = BUDGET.summary()
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "checked_at": report["checked_at"],
        "acceptance": report["acceptance"],
        "search": [{"status": x.get("http_status"), "count": x.get("result_count"), "error": x.get("error")} for x in search_rows],
        "deepseek_fetch": [{
            "url": x.get("requested_url"),
            "status": x.get("http_status"),
            "title": x.get("title"),
            "body_length": x.get("content_length"),
            "explicit_publish_date": x.get("explicit_publish_date_detected"),
            "identity_verified": x.get("identity_verified"),
            "body_extracted": x.get("body_extracted"),
            "error": x.get("error"),
        } for x in fetch_results],
        "crawl4ai": [{
            "url": x.get("requested_url"),
            "status": x.get("http_status"),
            "body_length": x.get("content_length"),
            "body_extracted": x.get("body_extracted"),
            "error": x.get("error"),
        } for x in report["tests"]["crawl4ai"]],
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
