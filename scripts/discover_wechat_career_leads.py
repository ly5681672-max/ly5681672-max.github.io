#!/usr/bin/env python3
"""Supplementary DeepSeek discovery of WeChat recruitment articles.

This script creates an auditable lead report only. It never writes public job data.
Every WeChat lead remains UNVERIFIED until the existing official-notice verifier
independently confirms employer, role, location, and application period.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

import requests

OUTPUT = Path("career-deepseek-wechat-report.json")
API_BASE = "https://api.deepseek.com/v1/tools"
QUERIES = [
    "site:mp.weixin.qq.com/s 广州 深圳 央企 国企 研究院 博士 招聘 正式岗 研发",
    "site:mp.weixin.qq.com/s 广东 国资委 研究院 博士 催化 化工 新材料 招聘",
    "site:mp.weixin.qq.com/s 广州 深圳 催化剂 研发工程师 博士 招聘",
    "site:mp.weixin.qq.com/s 东莞 惠州 佛山 研究院 新材料 研发 博士招聘",
    "site:mp.weixin.qq.com/s 广州 深圳 AI4S 计算材料 计算化学 DFT 招聘",
]
MAX_FETCH = 10
TARGET_CITIES = ("广州", "深圳", "佛山", "东莞", "惠州", "中山", "珠海")
ROLE_TERMS = (
    "招聘", "诚聘", "岗位", "研发工程师", "研究员", "副研究员", "助理研究员",
    "技术专家", "科学家", "研发岗", "人才引进", "社会招聘", "公开招聘",
)
DOMAIN_TERMS = (
    "催化", "化工", "材料", "计算化学", "计算材料", "第一性原理", "DFT",
    "微观动力学", "AI4S", "人工智能", "高通量", "反应工程", "分子筛",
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


def api_post(session: requests.Session, endpoint: str, payload: dict, timeout: int) -> dict:
    last_error = None
    for attempt in range(3):
        try:
            response = session.post(f"{API_BASE}/{endpoint}", json=payload, timeout=timeout)
            if response.status_code in (429, 500, 502, 503, 504) and attempt < 2:
                response.raise_for_status()
            response.raise_for_status()
            data = response.json()
            if not isinstance(data, dict):
                raise ValueError("DeepSeek returned a non-object JSON response")
            return data
        except (requests.RequestException, ValueError) as exc:
            last_error = exc
            if attempt == 2:
                raise
    raise RuntimeError(str(last_error))


def fetch_article(session: requests.Session, candidate: dict) -> dict:
    result = {
        "url": candidate["url"],
        "search_title": candidate.get("search_title", ""),
        "search_date": candidate.get("search_date", ""),
        "search_query": candidate.get("search_query", ""),
    }
    try:
        payload = api_post(session, "fetch", {"url": candidate["url"]}, 90)
        title = payload.get("title") or ""
        content = payload.get("content") or ""
        title_match = bool(title and candidate.get("search_title") and
                           normalized(title) == normalized(candidate["search_title"]))
        readable = len(content.strip()) >= 300
        city_hits = [city for city in TARGET_CITIES if city in content]
        role_hits = [term for term in ROLE_TERMS if term.casefold() in content.casefold()]
        domain_hits = [term for term in DOMAIN_TERMS if term.casefold() in content.casefold()]
        postdoc = any(term.casefold() in content.casefold() for term in POSTDOC_TERMS)
        soe_signals = [term for term in SOE_TERMS if term in content]
        relevant = bool(city_hits and role_hits and domain_hits)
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


def main() -> int:
    key = os.environ.get("DEEPSEEK_API_KEY", "").strip()
    report = {
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "source": "DeepSeek Search + Fetch",
        "selection_policy": (
            "Supplementary discovery only. Canonical WeChat /s/<hash> URLs are fetched; "
            "no lead is published as a confirmed vacancy."
        ),
        "queries": QUERIES,
        "search_results": [],
        "articles": [],
        "target_region_leads": [],
        "acceptance": {},
    }
    if not key:
        report["error"] = "DEEPSEEK_API_KEY is missing; supplementary discovery was skipped."
        OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"error": report["error"]}, ensure_ascii=False))
        return 0

    session = requests.Session()
    session.headers.update({
        "Authorization": f"Bearer {key}",
        "Content-Type": "application/json",
    })
    candidates: dict[str, dict] = {}
    for query in QUERIES:
        row = {"query": query}
        try:
            payload = api_post(session, "search", {"query": query, "count": 10, "need_content": True}, 60)
            results = payload.get("results") or []
            row["http_status"] = 200
            row["result_count"] = len(results)
            row["canonical_wechat_urls"] = 0
            for item in results:
                url = item.get("url") or ""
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
        text = title + " " + item.get("search_query", "")
        city = sum(city in text for city in TARGET_CITIES)
        role = sum(term in text for term in ROLE_TERMS)
        domain = sum(term in text for term in DOMAIN_TERMS)
        return city, role, domain, item.get("search_date", "")

    selected = sorted(candidates.values(), key=score, reverse=True)[:MAX_FETCH]
    for candidate in selected:
        report["articles"].append(fetch_article(session, candidate))

    report["target_region_leads"] = [
        item for item in report["articles"]
        if item.get("body_extracted") and item.get("identity_verified")
        and item.get("target_relevance_candidate")
    ]
    report["acceptance"] = {
        "search_queries_succeeded": sum(bool(x.get("http_status") == 200) for x in report["search_results"]),
        "unique_canonical_articles_discovered": len(candidates),
        "articles_fetched": len(report["articles"]),
        "readable_identity_verified_articles": sum(
            bool(x.get("body_extracted") and x.get("identity_verified")) for x in report["articles"]
        ),
        "target_region_recruitment_leads": len(report["target_region_leads"]),
        "public_jobs_added": 0,
        "publication_gate": "Existing official-notice verification remains mandatory.",
    }
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "checked_at": report["checked_at"],
        "acceptance": report["acceptance"],
        "articles": [{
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
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
