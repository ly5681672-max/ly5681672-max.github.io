"""Read-only recruitment discovery pilot using the existing Crawl4AI fetcher."""
import asyncio
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

from crawl_career_interview import fetch_source, summarize

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data"
OUTPUT = ROOT / "career-opportunities-crawl-report.json"
SEED_IDS = ("sinopec-guangzhou-engineering", "cas-guangzhou-chemistry",
            "sinopec-guangdong-materials")
ROLE = re.compile(r"博士后|招聘|招收|人才引进|岗位|校招|careers?|recruit|postdoc|job|zpxx|bshgzz", re.I)
RESEARCH = re.compile(r"催化|分子筛|环氧化|反应动力学|化学反应工程|计算化学|DFT|微观动力学|AI4S|cataly|kinetic|机器学习", re.I)
EXCLUDE = re.compile(r"业务经理|销售|sales|business manager|电催化|电化学|electrocatal", re.I)


def seed_urls(units, config):
    result = []
    for unit in units["units"]:
        if unit["id"] not in SEED_IDS:
            continue
        for source in unit["sources"]:
            url = source["url"]
            if urlparse(url).scheme == "https" and (
                "招聘信息" in source["label"] or "官方博士后工作站" in source["label"]
                or unit["id"] == "sinopec-guangdong-materials"
            ):
                result.append({"unit": unit["name"], "url": url})
    return result


def candidate_links(row, limit=2):
    base = row.get("final_url") or row["url"]
    host = urlparse(base).hostname
    if host != urlparse(row["url"]).hostname:
        return []
    scored = {}
    for link in row.get("internal_links", []):
        href = link.get("href") or ""
        label = link.get("text") or ""
        url = urldefrag(urljoin(base, href))[0]
        parsed = urlparse(url)
        if (parsed.scheme != "https" or parsed.hostname != host
                or url in (base, row["url"]) or not ROLE.search(label + " " + url)
                or EXCLUDE.search(label) or parsed.path.lower().endswith((".pdf", ".zip", ".docx", ".xlsx"))):
            continue
        score = 2 * bool(ROLE.search(label)) + 3 * bool(RESEARCH.search(label))
        if "博士后" in label or "博士" in label:
            score += 3
        scored[url] = max(score, scored.get(url, 0))
    return sorted(scored, key=lambda url: (-scored[url], url))[:limit]


def summarize_evidence(row):
    lines = (row.pop("markdown", "") or "").splitlines()
    row["candidate_excerpts"] = [
        line.strip()[:450] for line in lines
        if RESEARCH.search(line) and not EXCLUDE.search(line)
    ][:20]
    row["recruitment_excerpts"] = [
        line.strip()[:450] for line in lines if ROLE.search(line)
    ][:20]
    row["professional_fit_verified"] = False
    row["review_state"] = "UNVERIFIED_ROLE" if row["success"] else "SOURCE_UNREADABLE"
    row.pop("internal_links", None)
    return row


async def main():
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
    units = json.loads((DATA / "career_target_units.json").read_text(encoding="utf-8"))
    config = json.loads((DATA / "career_job_sources.json").read_text(encoding="utf-8"))
    seeds = seed_urls(units, config)
    if not seeds:
        raise RuntimeError("No registered recruitment seeds found")
    rows, seen = [], set()
    cfg = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, check_robots_txt=True, page_timeout=30000)
    async with AsyncWebCrawler(config=BrowserConfig(headless=True)) as crawler:
        for seed in seeds:
            if seed["url"] in seen:
                continue
            seen.add(seed["url"])
            row = await fetch_source(crawler, seed["url"], cfg, include_evidence=True)
            children = candidate_links(row) if row["success"] else []
            row.update(unit=seed["unit"], depth=0, discovered_detail_urls=children)
            rows.append(summarize_evidence(row))
            for url in children:
                if url in seen:
                    continue
                seen.add(url)
                detail = await fetch_source(crawler, url, cfg, include_evidence=True)
                detail.update(unit=seed["unit"], depth=1, discovered_from=seed["url"])
                rows.append(summarize_evidence(detail))
    report = {"checked_at": datetime.now(timezone.utc).isoformat(),
              "summary": summarize(rows), "seed_count": len(seeds), "sources": rows,
              "policy": "Discovery only. Excerpts and links are not verified vacancies; no public feed writes."}
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["summary"]["successful"]:
        raise SystemExit("No source fetched; pilot failed")


if __name__ == "__main__":
    asyncio.run(main())
