"""Recruitment discovery evidence, never automatic professional-fit approval."""
import asyncio
import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

from scripts.crawl_career_interview import fetch_source, summarize, recover_lpec, fetch_lpec_static, LPEC_URL

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data"
OUTPUT = ROOT / "career-opportunities-crawl-report.json"
ROLE = re.compile(r"博士后|招聘|招收|人才引进|岗位|校招|careers?|recruit|postdoc|job|zpxx|bshgzz", re.I)
RESEARCH = re.compile(r"催化|分子筛|环氧化|反应动力学|化学反应工程|计算化学|DFT|微观动力学|AI4S|cataly|kinetic|机器学习", re.I)
CORE = re.compile(r"分子筛|环氧化|热催化|多相催化|计算催化|理论计算|反应动力学|反应机理|催化剂.{0,12}筛选|AI4S|DFT|微观动力学|catalyst design|microkinetic", re.I)
EXCLUDE = re.compile(r"业务经理|销售经理|市场经理|sales|business manager|生产基地主任|总经理|仪器操作", re.I)
ELECTRO = re.compile(r"电催化|电化学|electrocatal", re.I)
CLOSED = re.compile(r"已结束|已截止|已招满|招聘取消|停止报名|拟录用|拟聘人员|录用结果|position closed", re.I)
ARTICLE_DATE = re.compile(r"/(20\d{2})(\d{2})/(?:t)?(20\d{2})(\d{2})(\d{2})")
VISIBLE_DATE = re.compile(r"(20\d{2})[-年./](\d{1,2})[-月./](\d{1,2})")


def seed_urls(units, config, plans):
    """Only registered public sources; preserve source type and geography."""
    seeds = {}
    def add(unit, url, kind):
        if urlparse(url).scheme == "https" and urlparse(url).hostname:
            seeds.setdefault(url, {"unit": unit, "url": url, "kind": kind})
    for unit in units["units"]:
        if unit["group"] not in ("soe", "research"):
            continue
        for source in unit["sources"]:
            if ROLE.search(source["label"]) or "就业网" in source["label"]:
                add(unit["name"], source["url"], "regional_institution")
    for source in config.get("postdoc_sources", []):
        if source["id"] in ("postdoc-lpec", "postdoc-giec", "postdoc-sustech-li", "postdoc-sustech-gao"):
            add(source["name"], source["monitor_url"], "regional_postdoc")
    for role in plans.get("position_evidence", []):
        if role["group"] in ("soe", "postdoc") and role.get("review_track") in ("investigate", "pending_scope"):
            add(role["unit"], role["source_url"], "regional_role")
    for row in config.get("crawl_discovery_sources", []):
        add(row["unit"], row["url"], row["kind"])
    return list(seeds.values())


def old_article(url, context, today):
    cutoff = today - timedelta(days=365)
    match = ARTICLE_DATE.search(urlparse(url).path)
    dates = []
    if match:
        dates.append((match[3], match[4], match[5]))
    dates.extend(VISIBLE_DATE.findall(context))
    for y, m, d in dates:
        try:
            if date(int(y), int(m), int(d)) < cutoff:
                return True
        except ValueError:
            continue
    return False


def candidate_links(row, today=None, limit=4):
    today = today or datetime.now(timezone.utc).date()
    base = row.get("final_url") or row["url"]
    host = urlparse(base).hostname
    if host != urlparse(row["url"]).hostname:
        return []
    links = list(row.get("internal_links", []))
    # Crawl4AI link labels can be absent: recover the actual visible Markdown anchor and surrounding line.
    for line in (row.get("markdown") or "").splitlines():
        for label, href in re.findall(r"\[([^\]]+)\]\((https?://[^\s)]+|/[^\s)]+)", line):
            links.append({"href": href, "text": label, "context": line})
    scored = {}
    rejected = set()
    for link in links:
        href = link.get("href") or ""
        label = link.get("text") or ""
        context = link.get("context") or label
        url = urldefrag(urljoin(base, href))[0]
        parsed = urlparse(url)
        if (parsed.scheme != "https" or parsed.hostname != host
                or url in (base, row["url"]) or parsed.path.lower().endswith((".pdf", ".zip", ".docx", ".xlsx"))):
            continue
        if CLOSED.search(label) or EXCLUDE.search(label) or old_article(url, context, today):
            rejected.add(url)
            continue
        # A URL substring alone is not evidence of a useful recruitment link.
        if not ROLE.search(label) or not re.search(r"[\u4e00-\u9fffA-Za-z]{3}", label):
            continue
        score = 3 * bool(ROLE.search(label)) + 5 * bool(CORE.search(label)) + 2 * bool(RESEARCH.search(label))
        if "博士" in label or "postdoc" in label.lower():
            score += 4
        if ELECTRO.search(label):
            score -= 5  # mixed teams stay conditional, never auto-approved
        scored[url] = max(score, scored.get(url, 0))
    return sorted((url for url in scored if url not in rejected), key=lambda url: (-scored[url], url))[:limit]


def summarize_evidence(row):
    body = row.pop("markdown", "") or ""
    lines = body.splitlines()
    row["candidate_excerpts"] = [line.strip()[:500] for line in lines
                                  if CORE.search(line) and not EXCLUDE.search(line)][:30]
    row["recruitment_excerpts"] = [line.strip()[:500] for line in lines
                                    if ROLE.search(line) and not CLOSED.search(line)][:30]
    row["professional_fit_verified"] = False
    row["review_state"] = "SOURCE_UNREADABLE"
    if row["success"]:
        if row["candidate_excerpts"] and row["recruitment_excerpts"]:
            row["review_state"] = "CANDIDATE_NEEDS_ROLE_REVIEW"
        else:
            row["review_state"] = "NO_ROLE_EVIDENCE"
    # Positive control tests retrieval of both independent task signals on a real source.
    row["benchmark_recovered"] = bool(row["success"] and row.get("kind") == "positive_control"
        and "分子筛" in body and re.search(r"AI4S|人工智能", body, re.I)
        and re.search(r"多相催化|催化反应", body))
    row.pop("internal_links", None)
    return row


async def fetch_with_recovery(crawler, url, cfg):
    row = await fetch_source(crawler, url, cfg, include_evidence=True)
    if not row["success"] and url == LPEC_URL:
        captured = []
        def read(u):
            body = fetch_lpec_static(u)
            captured.append(body)
            return body
        row = await recover_lpec(row, reader=read)
        if captured and row["success"]:
            row.update(markdown=captured[0], final_url=url, internal_links=[])
    return row


async def main():
    from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig, CacheMode
    units = json.loads((DATA / "career_target_units.json").read_text(encoding="utf-8"))
    config = json.loads((DATA / "career_job_sources.json").read_text(encoding="utf-8"))
    plans = json.loads((DATA / "career_recruitment_plans.json").read_text(encoding="utf-8"))
    seeds = seed_urls(units, config, plans)
    if not seeds:
        raise RuntimeError("No registered recruitment seeds found")
    rows, seen = [], set()
    cfg = CrawlerRunConfig(cache_mode=CacheMode.BYPASS, check_robots_txt=True, page_timeout=25000)
    async with AsyncWebCrawler(config=BrowserConfig(headless=True)) as crawler:
        # Process priority evidence first. Bound the crawl to registered seeds and 4 child links per directory.
        seeds.sort(key=lambda s: (s["kind"] != "positive_control", s["kind"] != "regional_role"))
        for seed in seeds:
            if seed["url"] in seen:
                continue
            seen.add(seed["url"])
            row = await fetch_with_recovery(crawler, seed["url"], cfg)
            children = candidate_links(row) if row["success"] and seed["kind"] not in ("positive_control", "regional_role") else []
            row.update(unit=seed["unit"], kind=seed["kind"], depth=0, discovered_detail_urls=children)
            rows.append(summarize_evidence(row))
            for url in children:
                if url in seen:
                    continue
                seen.add(url)
                detail = await fetch_with_recovery(crawler, url, cfg)
                detail.update(unit=seed["unit"], kind=seed["kind"], depth=1, discovered_from=seed["url"])
                rows.append(summarize_evidence(detail))
    regional = [r for r in rows if r["kind"] != "positive_control"]
    acceptance = {
        "live_benchmark_recovered": any(r["benchmark_recovered"] for r in rows),
        "regional_candidate_pages": sum(r["review_state"] == "CANDIDATE_NEEDS_ROLE_REVIEW" for r in regional),
        "regional_source_success": sum(r["success"] for r in regional),
        "verified_high_fit_vacancies": 0,
        "full_professional_acceptance": "PENDING_INDEPENDENT_ROLE_REVIEW",
    }
    report = {"checked_at": datetime.now(timezone.utc).isoformat(), "summary": summarize(rows),
              "seed_count": len(seeds), "acceptance": acceptance, "sources": rows,
              "policy": "Discovery only; benchmark outside target cities; candidate evidence is not an approved vacancy."}
    OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not acceptance["live_benchmark_recovered"] or not acceptance["regional_candidate_pages"]:
        raise SystemExit("Live discovery acceptance failed; preserve evidence")


if __name__ == "__main__":
    asyncio.run(main())
