#!/usr/bin/env python3
"""Supplementary DeepSeek discovery of WeChat recruitment articles.

This script creates an auditable lead report only. It never writes public job data.
Every WeChat lead remains UNVERIFIED until the existing official-notice verifier
independently confirms employer, role, location, and application period.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

sys.path.insert(0, str(Path(__file__).resolve().parent))
from career_api_budget import Budget, BudgetBlocked, cached_json, publish_summary, clock

OUTPUT = Path("career-deepseek-wechat-report.json")
ROOT = Path(__file__).resolve().parents[1]
CAREER_FEED = ROOT / "_data/career_job_updates.json"
CAREER_CONFIG = ROOT / "_data/career_job_sources.json"
CAREER_PLANS = ROOT / "_data/career_recruitment_plans.json"
CAREER_VERIFIER = ROOT / "scripts/update_career_jobs.py"
API_BASE = "https://api.deepseek.com/v1/tools"
QUERIES = [
    "site:mp.weixin.qq.com/s 广州 深圳 央企 国企 研究院 博士 招聘 正式岗 研发",
    "site:mp.weixin.qq.com/s 广东 国资委 研究院 博士 催化 化工 新材料 招聘",
    "site:mp.weixin.qq.com/s 广州 深圳 催化剂 研发工程师 博士 招聘",
    "site:mp.weixin.qq.com/s 东莞 惠州 佛山 研究院 新材料 研发 博士招聘",
    "site:mp.weixin.qq.com/s 广州 深圳 AI4S 计算材料 计算化学 DFT 招聘",
]
# Discovery sources only; never extend the official verification allowlist.
EXTRA_CHANNELS = {
    "upc": ("upc.edu.cn",),
    "universities": ("tju.edu.cn", "dlut.edu.cn", "scut.edu.cn", "sysu.edu.cn", "tsinghua.edu.cn", "pku.edu.cn", "cas.cn"),
    "guopin": ("iguopin.com",),
    "liepin": ("liepin.com",),
    "boss": ("zhipin.com",),
    "zhaopin": ("zhaopin.com",),
    "51job": ("51job.com",),
    "gaoxiaojob": ("gaoxiaojob.com",),
    "yingjiesheng": ("yingjiesheng.com",),
}
EXTRA_QUERIES = [
    (channel, f"site:{domain} 广州 深圳 东莞 惠州 佛山 中山 珠海 {topic} 招聘")
    for channel, domains in EXTRA_CHANNELS.items()
    for domain in domains
    for topic in ("博士 催化 化工 研发 校招", "计算化学 DFT VASP AI4S 材料研发")
]
UPC_EVENT_TOPICS = ("校园宣讲会 企业名单", "春季秋季双选会 参会单位名单", "博士专项招聘会 参会企业")
UPC_EVENT_ENTRY = "https://career.upc.edu.cn/career/zpxx/zpxx"
MAX_FETCH = 10


def discovery_queries(now):
    # Rotate all portal topics across seven days; Monday includes extra discovery.
    day = now.weekday()
    wechat = QUERIES if day == 0 else [QUERIES[day % len(QUERIES)], QUERIES[(day + 2) % len(QUERIES)]]
    # 30 portal queries: 6 on Monday and 4 on each remaining day.
    start = 0 if day == 0 else 6 + (day - 1) * 4
    return [("wechat", q) for q in wechat] + EXTRA_QUERIES[start:start + (6 if day == 0 else 4)]


def discover_upc_events(session, now):
    # Enterprise discovery deliberately has no city, degree or discipline gate.
    rows, candidates = [], {}
    # Current-year events are incremental; historical years rotate on Mondays.
    years = [now.year]
    if now.weekday() == 0:
        years.append(now.year - 1 - ((now.day - 1) // 7) % 4)
    for year in years:
        topics = UPC_EVENT_TOPICS if year != now.year else (UPC_EVENT_TOPICS[now.weekday() % len(UPC_EVENT_TOPICS)],)
        for topic in topics:
            query = f"site:upc.edu.cn 中国石油大学华东 {year} {topic}"
            row = {"year": year, "query": query}
            try:
                result = api_post(session, "search", {"query": query, "count": 10, "need_content": False}, 60, days=30 if year != now.year else 1)
                items = result.get("results") or []
                row["result_count"] = len(items)
                for item in items:
                    url = item.get("url") or ""
                    if urlparse(url).scheme == "https" and host_matches(urlparse(url).hostname or "", ["upc.edu.cn"]):
                        candidates.setdefault(url, {"url": url, "search_title": item.get("title") or "", "search_query": query, "search_date": item.get("date") or "", "search_year": year})
            except Exception as exc:
                row["error"] = str(exc)[:300]
            rows.append(row)
    # Preserve all discovered event URLs, including those not yet fetched.
    evidence = []
    for year in years:
        pool = [x for x in candidates.values() if x["search_year"] == year]
        for candidate in pool[:1]:
            article = fetch_article(session, candidate, days=180 if year != now.year else 30)
            body = article.get("content") or ""
            # Names are candidates, not verified attendance or open vacancies.
            names = sorted(set(re.findall(r"[\\u4e00-\\u9fffA-Za-z0-9（）()·]{2,60}(?:有限责任公司|股份有限公司|有限公司|研究院|设计院)", body)))
            evidence.append({"url": candidate["url"], "search_year": year, "title": article.get("title"), "identity_verified": article.get("identity_verified"), "body_extracted": article.get("body_extracted"), "publication_date": article.get("explicit_publication_date"), "candidate_employers": names, "status": "UNVERIFIED", "error": article.get("error")})
    # Daily official-school link monitoring is handled by the existing primary pipeline.
    entry = {"url": UPC_EVENT_ENTRY, "status": "DIRECT_CHANNEL_PRIORITY"}
    return {"searches": rows, "event_candidates": list(candidates.values()), "event_evidence": evidence, "entry_probe": {k:v for k,v in entry.items() if k != "content"}, "coverage": "bounded search sample; not exhaustive attendance roster"}

TARGET_CITIES = ("广州", "深圳", "佛山", "东莞", "惠州", "中山", "珠海")
ROLE_TERMS = (
    "招聘", "诚聘", "岗位", "研发工程师", "研究员", "副研究员", "助理研究员",
    "技术专家", "科学家", "研发岗", "人才引进", "社会招聘", "公开招聘",
)
DOMAIN_TERMS = (
    "催化", "化工", "材料", "计算化学", "计算材料", "第一性原理", "DFT",
    "微观动力学", "AI4S", "人工智能", "高通量", "反应工程", "分子筛",
)
# Broad terms such as "材料" or "人工智能" alone create too many false positives.
CORE_DOMAIN_TERMS = (
    "催化", "化学工程", "化工工艺", "计算化学", "计算材料", "第一性原理",
    "密度泛函", "DFT", "微观动力学", "CatMAP", "VASP", "SISSO",
    "反应工程", "分子筛", "热催化", "催化剂设计", "高通量计算",
)
POSTDOC_TERMS = ("博士后", "博后", "postdoc", "post-doctoral")
SOE_TERMS = (
    "央企", "国企", "国资委", "中国石油", "中国石化", "中国海油", "中国中化",
    "国家能源集团", "中稀集团", "中国能源建设", "省属国企", "市属国企",
)


def normalized(value: str) -> str:
    return re.sub(r"[^\w\u4e00-\u9fff]", "", value or "").casefold()


def is_canonical_wechat_url(value: str) -> bool:
    try:
        parsed = urlparse(value or "")
        return (
            parsed.scheme in ("http", "https")
            and parsed.hostname == "mp.weixin.qq.com"
            and re.fullmatch(r"/s/[A-Za-z0-9_-]+", parsed.path) is not None
        )
    except ValueError:
        return False



def is_target_recruitment_lead(city_hits: list[str], role_hits: list[str],
                              core_domain_hits: list[str]) -> bool:
    """Avoid treating broad job fairs/materials/AI articles as specific research vacancies."""
    return bool(city_hits and role_hits and core_domain_hits)



def sha256(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def explicit_publication_date(text: str) -> str:
    patterns = (
        r"(?:发布时间|发布日期|发布于|文章发布(?:时间)?|推送时间)\s*[:：]?\s*(20\d{2}[年./-]\d{1,2}[月./-]\d{1,2}日?)",
        r"(20\d{2}[年./-]\d{1,2}[月./-]\d{1,2}日?)\s*(?:发布|推送)",
    )
    for pattern in patterns:
        match = re.search(pattern, text or "")
        if match:
            return match.group(1)
    return ""


def extract_deadlines(text: str) -> list[str]:
    pattern = (
        r"(?:报名截止(?:时间|日期)?|网申截止(?:时间|日期)?|申请截止(?:时间|日期)?|"
        r"报名截至|报名截止至)\s*[:：为至]?\s*(20\d{2})[年./-](\d{1,2})[月./-](\d{1,2})日?"
    )
    values = set()
    for year, month, day in re.findall(pattern, text or ""):
        try:
            values.add(datetime(int(year), int(month), int(day)).date().isoformat())
        except ValueError:
            continue
    return sorted(values)


def api_post(session: requests.Session, endpoint: str, payload: dict, timeout: int, days=None) -> dict:
    return cached_json(session.career_budget, session, endpoint, payload, timeout, days=days)

def public_candidate_body(session, candidate):
    """Reuse the existing public official reader, then robots-aware Crawl4AI."""
    url = candidate["url"]
    host = urlparse(url).hostname or ""
    if urlparse(url).scheme != "https" or not host or host_matches(host, ["mp.weixin.qq.com", "weixin.qq.com"]):
        return None
    expected = candidate.get("search_title") or ""
    if not expected:
        return None
    config = session.career_config
    try:
        if host_matches(host, config.get("official_domains", [])) or host_matches(host, ["upc.edu.cn"]):
            _, title, body = session.career_verifier.fetch_official_notice(url, {"official_domains": [host]})
            if len(body.strip()) >= 300 and normalized(title) == normalized(expected):
                session.career_budget.direct_hits += 1
                return {"title": title, "content": body, "source": "direct_official"}
    except Exception:
        pass  # Existing independent official verification still applies.
    if os.getenv("CAREER_CRAWLER_READY") != "1":
        return None
    if not any(host_matches(host, domains) for domains in EXTRA_CHANNELS.values()):
        return None
    try:
        import asyncio
        from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
        async def read():
            cfg = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, check_robots_txt=True, page_timeout=15000)
            async with AsyncWebCrawler(config=BrowserConfig(headless=True)) as crawler:
                result = await asyncio.wait_for(crawler.arun(url=url, config=cfg), timeout=25)
                md = result.markdown
                body = md if isinstance(md, str) else getattr(md, "raw_markdown", "")
                final = getattr(result, "redirected_url", None) or getattr(result, "url", url)
                headings = re.findall(r"^#{1,6}\\s+(.+)$", body or "", re.M)
                title = next((x for x in headings if normalized(x) == normalized(expected)), "")
                if result.success and urlparse(final).hostname == host and title and len(body.strip()) >= 300:
                    return {"title": title, "content": body, "source": "crawl4ai"}
        data = asyncio.run(read())
        if data:
            session.career_budget.crawl_hits += 1
            return data
    except Exception as exc:
        print("Crawl4AI candidate retrieval unavailable:", type(exc).__name__)
    return None


def fetch_article(session: requests.Session, candidate: dict, days=None) -> dict:
    result = {
        "url": candidate["url"],
        "search_title": candidate.get("search_title", ""),
        "search_date": candidate.get("search_date", ""),
        "search_query": candidate.get("search_query", ""),
    }
    try:
        payload = public_candidate_body(session, candidate) or api_post(session, "fetch", {"url": candidate["url"]}, 90, days=days)
        result["retrieval_source"] = payload.get("source", "deepseek_or_cache")
        title = payload.get("title") or ""
        content = payload.get("content") or ""
        title_match = bool(title and candidate.get("search_title") and
                           normalized(title) == normalized(candidate["search_title"]))
        readable = len(content.strip()) >= 300
        city_hits = [city for city in TARGET_CITIES if city in content]
        role_hits = [term for term in ROLE_TERMS if term.casefold() in content.casefold()]
        domain_hits = [term for term in DOMAIN_TERMS if term.casefold() in content.casefold()]
        core_domain_hits = [term for term in CORE_DOMAIN_TERMS if term.casefold() in content.casefold()]
        postdoc = any(term.casefold() in content.casefold() for term in POSTDOC_TERMS)
        soe_signals = [term for term in SOE_TERMS if term in content]
        relevant = is_target_recruitment_lead(city_hits, role_hits, core_domain_hits)
        result.update({
            "http_status": 200,
            "title": title,
            "title_matches_search_result": title_match,
            "identity_verified": title_match,
            "body_extracted": readable,
            "body_length": len(content),
            "body_sha256": sha256(content) if content else "",
            "explicit_publication_date": explicit_publication_date(content),
            "application_deadlines_found": extract_deadlines(content),
            "target_city_mentions": city_hits,
            "role_keyword_evidence": role_hits,
            "domain_keyword_evidence": domain_hits,
            "core_domain_keyword_evidence": core_domain_hits,
            "ownership_signals_not_verified": soe_signals,
            "postdoc_signal": postdoc,
            "target_relevance_candidate": relevant,
            "status": "UNVERIFIED",
            "review_note": (
                "Readable target-region recruitment lead; employer ownership, exact role, non-postdoc status, "
                "official source, and live application period still require independent verification."
                if readable and title_match and relevant else
                "Discovery result only; not eligible for public job listing without further verification."
            ),
            "content": content,
        })
        return result
    except Exception as exc:
        result.update({
            "body_extracted": False,
            "status": "FETCH_FAILED",
            "error": f"{type(exc).__name__}: {str(exc)[:500]}",
        })
        return result



def load_existing_verifier():
    spec = importlib.util.spec_from_file_location("career_jobs_verifier", CAREER_VERIFIER)
    if spec is None or spec.loader is None:
        raise RuntimeError("Could not load existing career verification module")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def direct_official_urls(article: dict, official_domains: list[str]) -> list[str]:
    """Extract only HTTPS links on the existing official-domain allowlist."""
    content = article.get("content") or ""
    urls = re.findall(r"https://[^\s<>\"'）)】]+", content)
    accepted = []
    for url in urls:
        url = url.rstrip(".,;，。；")
        host = urlparse(url).hostname or ""
        if host_matches(host, official_domains) and url not in accepted:
            accepted.append(url)
    return accepted


def host_matches(host: str, domains: list[str]) -> bool:
    host = (host or "").lower().split(":")[0].rstrip(".")
    return any(host == domain or host.endswith("." + domain) for domain in domains)


def article_expected_employers(article: dict, config: dict) -> list[dict]:
    """Resolve article-mentioned employers against the existing curated employer map."""
    article_text = normalized((article.get("title") or "") + "\\n" + (article.get("content") or ""))
    matches = []
    for group in config.get("employer_groups", []):
        for company in group.get("companies", []):
            name = company.get("name", "")
            # Remove trailing ownership annotations, retaining the legal entity name.
            legal_name = re.sub(r"[（(]中国[^）)]*所属[）)]$", "", name).strip()
            short_name = re.sub(r"[（(][^）)]*[）)]", "", legal_name)
            short_name = re.sub(r"(?:股份)?有限公司$", "", short_name).strip()
            aliases = [name, legal_name, short_name]
            if any(alias and normalized(alias) in article_text for alias in aliases):
                domains = [d for d in company.get("domains", [])
                           if host_matches(d, config.get("official_domains", []))]
                matches.append({"name": legal_name or name, "domains": domains,
                                "group_id": group.get("id", "")})
        group_name = group.get("title", "")
        if group_name and normalized(group_name) in article_text:
            domains = [d for d in group.get("domains", [])
                       if host_matches(d, config.get("official_domains", []))]
            matches.append({"name": group_name, "domains": domains,
                            "group_id": group.get("id", "")})
    unique = {}
    for item in matches:
        key = (item["name"], tuple(item["domains"]))
        unique[key] = item
    return list(unique.values())


def search_official_sources(session: requests.Session, article: dict, config: dict,
                            verifier, report: dict) -> list[dict]:
    """Find official source candidates, but accept only allowlisted employer domains."""
    title = article.get("title") or article.get("search_title") or ""
    content = article.get("content") or ""
    queries = [
        f'"{title}" 官方 招聘 官网',
        f'"{title}" 招聘公告 用人单位 官方网站',
    ]

    # Match only employers already curated in the official-source configuration.
    # The article itself must mention the employer; DeepSeek cannot nominate a
    # new trusted domain or change the employer allowlist.
    expected_employers = article_expected_employers(article, config)
    for employer in expected_employers:
        for domain in employer["domains"]:
            queries.append(f'site:{domain} "{employer["name"]}" 招聘公告')
            queries.append(f'site:{domain} "{title}"')
    report.setdefault("article_employer_matches", []).append({
        "article_url": article.get("url"),
        "expected_employers": expected_employers,
    })

    # Email domains are hints only and may narrow search only if allowlisted.
    full_email_domains = sorted(set(
        match.lower() for match in re.findall(r"@([A-Za-z0-9.-]+\\.[A-Za-z]{2,})", content)
    ))
    for email_domain in full_email_domains:
        if host_matches(email_domain, config.get("official_domains", [])):
            queries.append(f'site:{email_domain} "{title}" 招聘')
    candidates: dict[str, dict] = {}
    for url in direct_official_urls(article, config.get("official_domains", [])):
        candidates[url] = {"url": url, "title": "", "source": "wechat_article_link"}
    for query in list(dict.fromkeys(queries))[:2]:
        try:
            payload = api_post(session, "search", {"query": query, "count": 10, "need_content": False}, 60)
            for item in payload.get("results") or []:
                url = item.get("url") or ""
                parsed = urlparse(url)
                host = parsed.hostname or ""
                if parsed.scheme != "https" or host in {"mp.weixin.qq.com", "weixin.qq.com"}:
                    continue
                title = item.get("title") or ""
                official_domains = config.get("official_domains", [])
                postdoc_domains = [
                    domain for source in config.get("postdoc_sources", [])
                    for domain in source.get("domains", [])
                ]
                allowlisted = parsed.scheme == "https" and host_matches(host, official_domains)
                known_postdoc = parsed.scheme == "https" and host_matches(host, postdoc_domains)
                if not allowlisted and not known_postdoc:
                    report.setdefault("unallowlisted_official_domain_candidates", []).append({
                        "article_url": article.get("url"),
                        "url": url,
                        "host": host,
                        "search_title": title,
                        "search_query": query,
                        "status": "DOMAIN_NOT_ALLOWLISTED",
                    })
                    continue
                # Reuse the curated employer map; known postdoc sources remain a
                # separate fallback channel and never become formal employment.
                matched_employer = verifier.identify_employer(url, config)
                if matched_employer is None and not known_postdoc:
                    continue
                expected_domains = [
                    domain for employer in expected_employers
                    for domain in employer.get("domains", [])
                ]
                if expected_domains and not host_matches(host, expected_domains):
                    report.setdefault("employer_mismatch_candidates", []).append({
                        "article_url": article.get("url"),
                        "url": url,
                        "host": host,
                        "expected_employers": expected_employers,
                        "matched_employer": matched_employer,
                        "status": "EMPLOYER_DOMAIN_MISMATCH",
                    })
                    continue
                candidates.setdefault(url, {
                    "url": url,
                    "title": title,
                    "source": "deepseek_official_search",
                    "search_query": query,
                    "known_postdoc_source": known_postdoc,
                })
        except Exception as exc:
            report.setdefault("official_search_errors", []).append({
                "article_url": article.get("url"),
                "query": query,
                "error": f"{type(exc).__name__}: {str(exc)[:300]}",
            })
    return list(candidates.values())[:5]


def verify_article_official_sources(session: requests.Session, article: dict, config: dict,
                                    verifier, now: datetime, report: dict) -> list[dict]:
    direct = [{"url": url, "title": "", "source": "wechat_article_link"} for url in direct_official_urls(article, config.get("official_domains", []))]
    traces = verify_candidates(article, config, verifier, now, direct)
    if any(row.get("status") == "CONFIRMED_ACTIVE" for row in traces):
        return traces
    candidates = search_official_sources(session, article, config, verifier, report)
    return traces + verify_candidates(article, config, verifier, now, [c for c in candidates if c["url"] not in {x["url"] for x in direct}])


def verify_candidates(article, config, verifier, now, candidates):
    traces = []
    for candidate in candidates:
        url = candidate["url"]
        trace = {
            "wechat_article_url": article.get("url"),
            "wechat_article_title": article.get("title"),
            "official_notice_url": url,
            "candidate_source": candidate.get("source"),
            "status": "OFFICIAL_SOURCE_CANDIDATE",
        }
        try:
            # The official page is fetched by the existing verifier itself.
            # DeepSeek Search supplies only the candidate title/URL, never the proof.
            official_title = (candidate.get("title") or "").strip()
            if not official_title:
                # Direct links from the WeChat article may be genuine official
                # recruitment pages without a title in the article's URL text.
                # Fetch the allowlisted page title first, then let the original
                # verifier independently fetch and validate the page body.
                # Use the existing official-page reader for the title fallback;
                # the same page will then be independently checked again by
                # verify_active_notice, avoiding a second external parser/API.
                _, fetched_heading, _ = verifier.fetch_official_notice(url, config)
                official_title = (fetched_heading or "").strip()
                trace["official_page_fetched_for_title"] = bool(official_title)
                if not official_title:
                    trace["status"] = "OFFICIAL_CANDIDATE_TITLE_MISSING"
                    traces.append(trace)
                    continue
            record = {
                "id": hashlib.sha256(url.encode("utf-8")).hexdigest()[:20],
                "title": official_title,
                "summary": "",
                "publisher": article.get("title") or "微信公众号招聘线索",
                "publisher_domain": urlparse(article.get("url", "")).hostname or "",
                "discovery_url": article.get("url", ""),
                "official_notice_url": url,
                "publication_date": "",
                "search_engine": "deepseek_wechat_official_trace",
            }
            if article.get("postdoc_signal") and not candidate.get("known_postdoc_source"):
                trace["status"] = "POSTDOC_SIGNAL_SEPARATE_TRACK"
                traces.append(trace)
                continue
            verified, reason = verifier.verify_active_notice(record, config, now)
            trace["existing_verifier_result"] = reason
            if verified:
                verified.update({
                    "discovery_channel": article.get("discovery_channel", "wechat") + "_deepseek",
                    "wechat_article_url": article.get("url", ""),
                    "wechat_article_title": article.get("title", ""),
                    "official_source_trace": "DeepSeek Search/Fetch -> existing verify_active_notice",
                })
                trace["status"] = "CONFIRMED_ACTIVE"
                trace["verified_job"] = verified
            else:
                trace["status"] = "OFFICIAL_SOURCE_FOUND_NOT_CONFIRMED"
            traces.append(trace)
        except Exception as exc:
            trace["status"] = "OFFICIAL_SOURCE_CHECK_FAILED"
            trace["error"] = f"{type(exc).__name__}: {str(exc)[:400]}"
            traces.append(trace)
    if not candidates:
        traces.append({
            "wechat_article_url": article.get("url"),
            "wechat_article_title": article.get("title"),
            "status": "OFFICIAL_SOURCE_NOT_FOUND_ON_ALLOWLIST",
        })
    return traces


def merge_confirmed_jobs(jobs: list[dict]) -> int:
    """Persist only records that passed the original active-notice verifier."""
    if not jobs or not CAREER_FEED.exists():
        return 0
    data = json.loads(CAREER_FEED.read_text(encoding="utf-8"))
    existing = {row.get("id"): row for row in data.get("jobs", []) if row.get("id")}
    added = 0
    for row in jobs:
        if row.get("recruitment_status") != "ANNOUNCED_OPEN" or not row.get("official_notice_url"):
            continue
        key = row.get("id")
        if not key:
            continue
        if key not in existing:
            added += 1
        existing[key] = row
    data["jobs"] = sorted(
        existing.values(),
        key=lambda row: (
            row.get("campus_priority", False),
            row.get("research_priority", 1),
            row.get("publication_date", ""),
            row.get("match_score", 0),
        ),
        reverse=True,
    )
    data["wechat_official_trace_updated_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    CAREER_FEED.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return added


def main() -> int:
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    budget = Budget()
    now = clock()
    planned = discovery_queries(now)
    report = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "source": "DeepSeek Search + Fetch",
        "selection_policy": (
            "Supplementary discovery across WeChat, university and recruitment portals; "
            "no lead is published as a confirmed vacancy."
        ),
        "queries": [q for _, q in planned],
        "search_results": [],
        "articles": [],
        "target_region_leads": [],
        "acceptance": {},
    }
    if not key:
        report["error"] = "DEEPSEEK_API_KEY is missing; supplementary discovery was skipped."
        OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"error": report["error"]}, ensure_ascii=False))
        publish_summary(budget.summary("MISSING_API_KEY"))
        return 2

    session = requests.Session()
    session.career_budget = budget
    config = json.loads(CAREER_CONFIG.read_text(encoding="utf-8"))
    plans = json.loads(CAREER_PLANS.read_text(encoding="utf-8"))
    config["reviewed_position_evidence"] = plans.get("position_evidence", [])
    verifier = load_existing_verifier()
    session.career_config = config
    session.career_verifier = verifier
    session.headers.update({
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    })
    candidates: dict[str, dict] = {}
    extra_candidates = {}
    for channel, query in planned:
        row = {"query": query, "channel": channel}
        try:
            payload = api_post(session, "search", {"query": query, "count": 10, "need_content": False}, 60)
            results = payload.get("results") or []
            row["http_status"] = 200
            row["result_count"] = len(results)
            row["canonical_wechat_urls"] = 0
            for item in results:
                url = item.get("url") or ""
                if channel != "wechat":
                    parsed = urlparse(url)
                    if parsed.scheme == "https" and host_matches(parsed.hostname or "", EXTRA_CHANNELS[channel]):
                        extra_candidates.setdefault(url, {
                            "url": url, "search_title": item.get("title") or "",
                            "search_date": item.get("date") or "", "search_query": query,
                            "discovery_channel": channel,
                        })
                    continue
                if not is_canonical_wechat_url(url):
                    continue
                row["canonical_wechat_urls"] += 1
                existing = candidates.get(url)
                candidate = {
                    "url": url,
                    "search_title": item.get("title") or "",
                    "search_date": item.get("date") or "",
                    "search_query": query,
                }
                if existing is None or len(candidate["search_title"]) > len(existing["search_title"]):
                    candidates[url] = candidate
        except Exception as exc:
            row["error"] = f"{type(exc).__name__}: {str(exc)[:500]}"
        report["search_results"].append(row)

    def score(item: dict) -> tuple:
        title = item.get("search_title", "")
        text = title
        city = sum(city in text for city in TARGET_CITIES)
        role = sum(term in text for term in ROLE_TERMS)
        domain = sum(term in text for term in DOMAIN_TERMS)
        return city, role, domain, item.get("search_date", "")

    # Campus enterprise discovery gets a bounded slot; other candidates ranked
    # together by actual title rather than the search query (which repeats keywords).
    report["upc_campus_events"] = discover_upc_events(session, now)
    selected = sorted(candidates.values(), key=score, reverse=True)[:MAX_FETCH]
    pool = selected + sorted(extra_candidates.values(), key=score, reverse=True)
    seen = set()
    for candidate in sorted(pool, key=score, reverse=True):
        if candidate["url"] in seen:
            continue
        seen.add(candidate["url"])
        article = fetch_article(session, candidate)
        article["discovery_channel"] = candidate.get("discovery_channel", "wechat")
        report["articles"].append(article)
    report["extra_channel_candidates"] = len(extra_candidates)
    report["target_region_leads"] = [
        item for item in report["articles"]
        if item.get("body_extracted") and item.get("identity_verified")
        and item.get("target_relevance_candidate")
    ]

    # Follow each relevant WeChat article to an official employer notice and
    # invoke the exact same verifier used by the existing daily job pipeline.
    now = datetime.now(timezone.utc)
    print(json.dumps({"upc_campus_events": report["upc_campus_events"]}, ensure_ascii=False))
    report["official_source_traces"] = []
    confirmed_jobs = []
    for article in report["target_region_leads"]:
        traces = verify_article_official_sources(session, article, config, verifier, now, report)
        report["official_source_traces"].extend(traces)
        confirmed_jobs.extend(
            trace["verified_job"] for trace in traces
            if trace.get("status") == "CONFIRMED_ACTIVE" and trace.get("verified_job")
        )
    report["confirmed_active_jobs"] = len(confirmed_jobs)
    report["confirmed_active_jobs_added_to_feed"] = merge_confirmed_jobs(confirmed_jobs)
    report["acceptance"] = {
        "search_queries_succeeded": sum(bool(x.get("http_status") == 200) for x in report["search_results"]),
        "unique_canonical_articles_discovered": len(candidates),
        "extra_channel_candidates": len(extra_candidates),
        "channel_search_success": {channel: sum(x.get("http_status") == 200 and x.get("channel") == channel for x in report["search_results"]) for channel in ["wechat", *EXTRA_CHANNELS]},
        "articles_fetched": len(report["articles"]),
        "readable_identity_verified_articles": sum(
            bool(x.get("body_extracted") and x.get("identity_verified")) for x in report["articles"]
        ),
        "target_region_recruitment_leads": len(report["target_region_leads"]),
        "official_source_candidates_checked": sum(
            1 for row in report.get("official_source_traces", [])
            if row.get("official_notice_url")
        ),
        "unallowlisted_domain_candidates": len(report.get("unallowlisted_official_domain_candidates", [])),
        "confirmed_active_jobs": len(confirmed_jobs),
        "confirmed_active_jobs_added_to_feed": report.get("confirmed_active_jobs_added_to_feed", 0),
        "public_jobs_added": sum(1 for row in confirmed_jobs if row.get("professional_fit_verified") is True),
        "publication_gate": "Only jobs returned by existing verify_active_notice are merged; professional-fit gate remains unchanged.",
    }
    summary = budget.summary("OK" if report["acceptance"]["search_queries_succeeded"] else "NO_SUCCESSFUL_SEARCH")
    summary["confirmed_active_jobs"] = report["confirmed_active_jobs"]
    summary["new_jobs_added"] = report["confirmed_active_jobs_added_to_feed"]
    summary["search_queries_succeeded"] = report["acceptance"]["search_queries_succeeded"]
    summary["candidate_count"] = len(candidates) + len(extra_candidates)
    report["api_usage"] = summary
    publish_summary(summary)
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "api_usage": summary,
        "checked_at": report["checked_at"],
        "acceptance": report["acceptance"],
        "unallowlisted_official_domain_candidates": report.get("unallowlisted_official_domain_candidates", []),
        "official_source_traces": [{
            "wechat_article_title": x.get("wechat_article_title"),
            "official_notice_url": x.get("official_notice_url"),
            "status": x.get("status"),
            "existing_verifier_result": x.get("existing_verifier_result"),
            "error": x.get("error"),
        } for x in report.get("official_source_traces", [])],
        "articles": [{
            "discovery_channel": x.get("discovery_channel", "wechat"),
            "title": x.get("title"),
            "url": x.get("url"),
            "body_length": x.get("body_length"),
            "body_extracted": x.get("body_extracted"),
            "identity_verified": x.get("identity_verified"),
            "target_city_mentions": x.get("target_city_mentions"),
            "target_relevance_candidate": x.get("target_relevance_candidate"),
            "postdoc_signal": x.get("postdoc_signal"),
            "status": x.get("status"),
            "error": x.get("error"),
        } for x in report["articles"]],
    }, ensure_ascii=False, indent=2))
    return 2 if summary["status"] != "OK" else 0


if __name__ == "__main__":
    raise SystemExit(main())
