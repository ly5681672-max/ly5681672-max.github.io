#!/usr/bin/env python3
"""Daily discovery of Guangzhou-relevant SOE/central-SOE research and job notices.

Google News RSS is used only as a discovery index. Results are retained only
when the publisher domain is on the explicit official/aggregator allowlist.
Every automated result remains PROVISIONAL (official-domain candidate) or
UNVERIFIED (aggregator lead); it is never presented as a confirmed vacancy.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import hashlib
import html
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "_data/career_job_sources.json"
OUTPUT = ROOT / "_data/career_job_updates.json"
REPORT = ROOT / "career-job-monitor-report.json"
GOOGLE_RSS = "https://news.google.com/rss/search?q={query}&hl=zh-CN&gl=CN&ceid=CN:zh-Hans"
BING_RSS = "https://www.bing.com/news/search?q={query}&format=rss&setlang=zh-hans&cc=cn"
USER_AGENT = "Mozilla/5.0 (compatible; CareerResearchMonitor/1.0; +https://ly5681672-max.github.io/career-planning/)"


def host_matches(host: str, domains: list[str]) -> bool:
    host = (host or "").lower().split(":")[0].rstrip(".")
    return any(host == d or host.endswith("." + d) for d in domains)


def strip_html(value: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", html.unescape(value or ""))).strip()


def classify(text: str, config: dict) -> list[str]:
    folded = text.casefold()
    # Standalone AI/algorithm/energy keywords are not chemical-engineering evidence.
    # Research scope comes from the published academic website.
    if any(term.casefold() in folded for term in config.get("excluded_terms", [])):
        return []
    return [
        category for category, terms in config["industry_terms"].items()
        if any(term.casefold() in folded for term in terms)
    ]


def has_guangzhou_evidence(text: str, config: dict) -> bool:
    return any(term in text for term in config["guangzhou_terms"])


def is_role_notice(text: str, config: dict) -> bool:
    folded = text.casefold()
    return any(term.casefold() in folded for term in config["role_terms"])


def relevance_score(text: str, categories: list[str]) -> int:
    score = 0
    if "博士" in text or "博士后" in text:
        score += 5
    if "研究院" in text or "研究所" in text or "技术中心" in text:
        score += 3
    if "广州" in text or "黄埔" in text:
        score += 4
    if "招聘" in text or "岗位" in text or "人才引进" in text:
        score += 2
    score += 2 * len(categories)
    return score


def parse_date(value: str) -> str:
    try:
        dt = parsedate_to_datetime(value)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).date().isoformat()
    except Exception:
        return ""


def resolve_allowed_url(url: str, allowed_domains: list[str]) -> str:
    """Follow search-engine redirects only when the final host is allowlisted."""
    try:
        req = Request(url, headers={"User-Agent": USER_AGENT})
        with urlopen(req, timeout=12) as response:
            final_url = response.geturl()
        if host_matches(urlparse(final_url).hostname or "", allowed_domains):
            return final_url
    except Exception:
        pass
    return ""


def fetch_feed(query: str, engine: str) -> bytes:
    template = GOOGLE_RSS if engine == "google" else BING_RSS
    url = template.format(query=quote(query, safe=""))
    req = Request(url, headers={"User-Agent": USER_AGENT})
    for attempt in range(3):
        try:
            with urlopen(req, timeout=25) as response:
                return response.read()
        except HTTPError as exc:
            if exc.code not in (408, 429, 500, 502, 503, 504) or attempt == 2:
                raise
        except (URLError, TimeoutError):
            if attempt == 2:
                raise
        time.sleep(2 ** attempt)


def item_to_record(item: ET.Element, query: str, config: dict, now: datetime) -> dict | None:
    title = strip_html(item.findtext("title", ""))
    description = strip_html(item.findtext("description", ""))
    link = (item.findtext("link", "") or "").strip()
    source_node = item.find("source")
    source_name = strip_html(source_node.text if source_node is not None else "")
    source_url = source_node.attrib.get("url", "") if source_node is not None else ""
    source_host = (urlparse(source_url).hostname or urlparse(link).hostname or "").lower()
    allowed_domains = config["official_domains"] + config["discovery_domains"]
    official = host_matches(source_host, config["official_domains"])
    discovery = host_matches(source_host, config["discovery_domains"])
    resolved_url = ""
    if not (official or discovery) and link:
        resolved_url = resolve_allowed_url(link, allowed_domains)
        source_host = (urlparse(resolved_url).hostname or "").lower()
        official = host_matches(source_host, config["official_domains"])
        discovery = host_matches(source_host, config["discovery_domains"])
    if not (official or discovery) or not title or not link:
        return None

    text = title + " " + description
    if not is_role_notice(text, config):
        return None
    categories = classify(text, config)
    if not categories:
        return None
    explicit_location = has_guangzhou_evidence(text, config)
    if not explicit_location:
        return None

    published = parse_date(item.findtext("pubDate", ""))
    if published:
        try:
            if datetime.fromisoformat(published).date() < (now.date() - timedelta(days=config["lookback_days"])):
                return None
        except ValueError:
            pass

    official_url = (resolved_url or resolve_allowed_url(link, config["official_domains"])) if official else ""
    source_home = source_url if source_url.startswith("https://") else ("https://" + source_host if source_host else "")
    digest = hashlib.sha256((title + "|" + source_host).encode("utf-8")).hexdigest()[:16]
    status = "PROVISIONAL" if official else "UNVERIFIED"
    return {
        "id": digest,
        "title": title,
        "summary": description[:650],
        "publisher": source_name or source_host,
        "publisher_domain": source_host,
        "publisher_type": "official_domain" if official else "discovery_platform",
        "publication_date": published,
        "location": "公告文本命中广州相关地点；实际工作地点仍需核实" if explicit_location else "检索词命中广州，但公告摘要未明确工作地点；需核实",
        "industry_tags": categories,
        "match_score": relevance_score(text, categories),
        "status": status,
        "status_note": ("官方域名检索候选，需打开公告核对岗位、招聘对象、截止日期及实际工作地点。" if explicit_location else "官方域名检索候选，但摘要未明确广州工作地点，需打开公告核实。") if official else "第三方平台发现线索，尚未回溯到用人单位官方公告，不作为正式招聘依据。",
        "official_notice_url": official_url,
        "publisher_url": source_home,
        "discovery_url": link,
        "search_query": query,
        "retrieved_at": now.isoformat(timespec="seconds"),
    }


def gather(config: dict, now: datetime | None = None) -> tuple[dict, dict]:
    now = now or datetime.now(timezone.utc)
    jobs: dict[str, dict] = {}
    engines = ("google",)
    report = {"queries_total": len(config["queries"]) * len(engines), "queries_succeeded": 0, "errors": [], "accepted": 0, "discarded_or_irrelevant": 0, "sample_publishers": []}
    for engine in engines:
      for query in config["queries"]:
        try:
            root = ET.fromstring(fetch_feed(query, engine))
            report["queries_succeeded"] += 1
            for item in root.findall("./channel/item"):
                source_node = item.find("source")
                source_url = source_node.attrib.get("url", "") if source_node is not None else ""
                if len(report["sample_publishers"]) < 40:
                    report["sample_publishers"].append({
                        "title": strip_html(item.findtext("title", ""))[:160],
                        "publisher": strip_html(source_node.text if source_node is not None else ""),
                        "publisher_domain": (urlparse(source_url).hostname or "").lower(),
                    })
                record = item_to_record(item, query, config, now)
                if record:
                    record["search_engine"] = engine
                    previous = jobs.get(record["id"])
                    if previous and previous["status"] == "PROVISIONAL" and record["status"] == "UNVERIFIED":
                        continue
                    jobs[record["id"]] = record
                else:
                    report["discarded_or_irrelevant"] += 1
        except Exception as exc:
            report["errors"].append({"query": query, "engine": engine, "error": type(exc).__name__, "http_status": getattr(exc, "code", None)})

    if report["queries_succeeded"] == 0:
        raise RuntimeError("All discovery feeds failed; existing published job data was not changed.")

    # Retain recent records from earlier successful runs if a feed temporarily omits them.
    if OUTPUT.exists():
        try:
            old = json.loads(OUTPUT.read_text(encoding="utf-8"))
            cutoff = (now.date() - timedelta(days=config["lookback_days"])).isoformat()
            for item in old.get("jobs", []):
                text = item.get("title", "") + " " + item.get("summary", "")
                tags = classify(text, config)
                allowed = config["official_domains"] + config["discovery_domains"]
                if (item.get("id") and tags and has_guangzhou_evidence(text, config)
                        and is_role_notice(text, config)
                        and host_matches(item.get("publisher_domain", ""), allowed)
                        and (not item.get("publication_date") or item["publication_date"] >= cutoff)):
                    item = dict(item, industry_tags=tags, match_score=relevance_score(text, tags))
                    jobs.setdefault(item["id"], item)
        except Exception:
            report["errors"].append({"query": "previous-data-merge", "error": "PreviousDataUnreadable"})

    records = sorted(jobs.values(), key=lambda x: (x.get("match_score", 0), x.get("publication_date", "")), reverse=True)
    report["accepted"] = len(records)
    data = {
        "generated_at": now.isoformat(timespec="seconds"),
        "location_priority": "广东省广州市",
        "profile_basis": config.get("profile_basis", {}),
        "lookback_days": config["lookback_days"],
        "source_policy": "Google News RSS 仅作发现索引；仅收录白名单官方域名或明确标记的第三方线索；自动结果不等于已确认岗位。",
        "queries_succeeded": report["queries_succeeded"],
        "queries_total": report["queries_total"],
        "jobs": records,
    }
    return data, report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if args.dry_run == args.apply:
        parser.error("choose exactly one of --dry-run or --apply")
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    data, report = gather(config)
    REPORT.write_text(json.dumps({"report": report, "data": data}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.apply:
        OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Updated {OUTPUT.relative_to(ROOT)} with {len(data['jobs'])} candidate(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
