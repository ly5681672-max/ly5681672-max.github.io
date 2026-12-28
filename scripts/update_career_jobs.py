#!/usr/bin/env python3
"""Daily discovery of target-city SOE/central-SOE research and job notices.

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
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import time
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlparse, urljoin
from urllib.request import Request, urlopen
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "_data/career_job_sources.json"
PLAN_DATA = ROOT / "_data/career_recruitment_plans.json"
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


def research_priority(text: str, config: dict) -> int:
    """Rank subject match, not keyword count or verified job eligibility."""
    folded = text.casefold()
    for level in (4, 3, 2):
        if any(term.casefold() in folded for term in config.get("research_priority_terms", {}).get(str(level), [])):
            return level
    return 1


def has_target_city_evidence(text: str, config: dict) -> bool:
    # Candidate discovery only; a city anywhere in an announcement is not proof of work location.
    terms = config.get("target_city_terms") or config.get("guangzhou_terms", [])
    return any(term.casefold() in text.casefold() for term in terms)


def notice_excerpt(body: str, config: dict) -> str:
    """Short, verbatim context around a relevant term; never infer a job duty."""
    terms = [term for level in ("4", "3", "2") for term in config.get("research_priority_terms", {}).get(level, [])]
    folded = body.casefold()
    for term in terms:
        index = folded.find(term.casefold())
        if index >= 0:
            start = max(0, index - 65)
            end = min(len(body), index + len(term) + 100)
            return "公告全文片段（非逐岗职责证明）：" + body[start:end].strip()
    return "具体科研职责待逐岗核实。"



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


def is_postdoc_title(title: str) -> bool:
    return any(term in title.casefold() for term in ("博士后", "博后", "postdoc", "post-doctoral"))


def annotate_recruitment(record: dict, text: str, config: dict, now: datetime) -> dict:
    """Keep recruitment type, recency and verified eligibility separate."""
    campus = any(term.casefold() in text.casefold() for term in config.get("campus_terms", []))
    if is_postdoc_title(record.get("title", "")):
        kind = "博士后招聘"
        campus = False
    elif campus:
        kind = "校园招聘"
    elif is_postdoc_title(text):
        kind = "博士后招聘"
    elif "实习" in text:
        kind = "实习招聘"
    elif "社招" in text or "社会招聘" in text:
        kind = "社会招聘"
    else:
        kind = "招聘类型待核实"

    # Only explicit, unambiguous full application-deadline dates are extracted.
    # Do not infer a deadline from the publication date or a graduation cohort.
    matches = re.findall(r"(?:报名截止(?:时间|日期)?|网申截止(?:时间|日期)?|申请截止(?:时间|日期)?|报名截至|报名截止至)\s*[:：为至]?\s*(20\d{2})[年./-](\d{1,2})[月./-](\d{1,2})日?", text)
    deadlines = set()
    for year, month, day in matches:
        try:
            deadlines.add(datetime(int(year), int(month), int(day)).date().isoformat())
        except ValueError:
            continue
    deadline = next(iter(deadlines)) if len(deadlines) == 1 else ""
    today = (now + timedelta(hours=8)).date()
    published = record.get("publication_date", "")
    recent = bool(published and published >= (today - timedelta(days=config.get("recent_days", 45))).isoformat())
    if deadline and deadline < today.isoformat():
        timing = "摘要所示报名截止日期已过，供历史参考"
        group = "archive"
    elif deadline:
        timing = "摘要所示截止日期尚未过去，报名状态须以原公告核实"
        group = "campus" if campus else "other"
    elif recent:
        timing = "近期发布线索，报名截止日期与有效性待核实"
        group = "campus" if campus else "other"
    else:
        timing = "历史或发布日期不明线索，是否仍可报名待核实"
        group = "archive"
    record.update(recruitment_type=kind, campus_priority=campus,
                  application_deadline=deadline, timing_note=timing,
                  display_group=group)
    return record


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
    explicit_location = has_target_city_evidence(text, config)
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
    record = {
        "id": digest,
        "title": title,
        "summary": description[:650],
        "publisher": source_name or source_host,
        "publisher_domain": source_host,
        "publisher_type": "official_domain" if official else "discovery_platform",
        "publication_date": published,
        "location": "公告文本命中目标城市；实际工作地点仍需核实" if explicit_location else "检索词命中目标城市，但公告摘要未明确工作地点；需核实",
        "industry_tags": categories,
        "research_priority": research_priority(text, config),
        "match_score": relevance_score(text, categories),
        "status": status,
        "status_note": ("官方域名检索候选，需打开公告核对岗位、招聘对象、截止日期及实际工作地点。" if explicit_location else "官方域名检索候选，但摘要未明确目标城市工作地点，需打开公告核实。") if official else "第三方平台发现线索，尚未回溯到用人单位官方公告，不作为正式招聘依据。",
        "official_notice_url": official_url,
        "publisher_url": source_home,
        "discovery_url": link,
        "search_query": query,
        "retrieved_at": now.isoformat(timespec="seconds"),
    }
    return annotate_recruitment(record, text, config, now)


class NoticeText(HTMLParser):
    """Extract visible text, not scripts or hidden metadata."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.headings = []
        self.skip = 0
        self.heading = 0

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style", "noscript"):
            self.skip += 1
        if tag in ("title", "h1", "h2"):
            self.heading += 1

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript") and self.skip:
            self.skip -= 1
        if tag in ("title", "h1", "h2") and self.heading:
            self.heading -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)
            if self.heading:
                self.headings.append(data)


def fetch_official_notice(url: str, config: dict) -> tuple[str, str, str]:
    if urlparse(url).scheme != "https" or not host_matches(urlparse(url).hostname or "", config["official_domains"]):
        raise ValueError("Not an HTTPS official notice URL")
    with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=15) as response:
        final_url = response.geturl()
        if urlparse(final_url).scheme != "https" or not host_matches(urlparse(final_url).hostname or "", config["official_domains"]):
            raise ValueError("Notice redirected outside official domains")
        raw = response.read(2_000_001)
        if len(raw) > 2_000_000 or response.headers.get_content_type() != "text/html":
            raise ValueError("Unsupported notice format")
        charset = response.headers.get_content_charset()
    parser = NoticeText()
    if charset:
        content = raw.decode(charset, errors="strict")
    else:
        try:
            content = raw.decode("utf-8", errors="strict")
        except UnicodeDecodeError:
            content = raw.decode("gb18030", errors="strict")
    parser.feed(content)
    return final_url, " ".join(parser.headings), " ".join(parser.parts)


DATE_PATTERN = r"(20\d{2})[年./-]\s*(\d{1,2})[月./-]\s*(\d{1,2})日?"
PERIOD_PATTERN = re.compile(r"(?:报名时间|网申时间|申请时间|报名起止时间|报名起止日期)\s*[:：为]?\s*" + DATE_PATTERN + r"\s*(?:\d{1,2}[:：]\d{2})?\s*(?:至|到|—|–|~|～|-)\s*" + DATE_PATTERN)


def identify_employer(url: str, config: dict) -> dict | None:
    """Use curated employer-specific official domains, never query keywords."""
    host = urlparse(url).hostname or ""
    for group in config.get("employer_groups", []):
        for company in group.get("companies", []):
            if host_matches(host, company["domains"]):
                return {
                    "employer_group": group["id"],
                    "employer_group_title": group["title"],
                    "employer_name": company["name"],
                    "employer_evidence": company["evidence"],
                    "stock_code": company.get("stock_code", ""),
                    "exchange": company.get("exchange", ""),
                }
        if host_matches(host, group.get("domains", [])):
            return {
                "employer_group": group["id"],
                "employer_group_title": group["title"],
                "employer_name": "",
                "employer_evidence": "",
                "stock_code": "",
                "exchange": "",
            }
    return None


def match_reviewed_role(record: dict, body: str, config: dict) -> dict:
    """Only a curated, specific role with a still-present verbatim evidence quote can qualify."""
    norm = lambda value: re.sub(r"\s+", "", value).casefold()
    matches = []
    for role in config.get("reviewed_position_evidence", []):
        quote = role.get("fit_evidence_quote", "")
        if (role.get("professional_fit_verified") is True
                and role.get("review_track") == "investigate"
                and role.get("position") and role.get("personal_advantage")
                and quote.strip()
                and (role.get("official_notice_url") or role.get("source_url")) == record.get("official_notice_url")
                and role.get("notice_title") == record.get("title")
                and norm(quote) in norm(body)):
            matches.append(role)
    if len(matches) != 1:
        return {"professional_fit_verified": False}
    role = matches[0]
    return {"professional_fit_verified": True, "matched_position": role["position"],
            "fit_evidence_quote": role["fit_evidence_quote"],
            "personal_advantage": role["personal_advantage"], "matched_role_id": role["id"]}


def verify_active_notice(record: dict, config: dict, now: datetime) -> tuple[dict | None, str]:
    """Fail closed: an index date or snippet is never evidence of active recruitment."""
    url = record.get("official_notice_url", "")
    if not url:
        return None, "no_official_notice"
    try:
        final_url, heading, body = fetch_official_notice(url, config)
    except Exception:
        return None, "official_notice_unreadable"
    employer = identify_employer(final_url, config)
    postdoc = is_postdoc_title(record.get("title", ""))
    if employer is None and postdoc:
        host = urlparse(final_url).hostname or ""
        for source in config.get("postdoc_sources", []):
            if host_matches(host, source["domains"]):
                employer = {"employer_group": "postdoc", "employer_group_title": "每日博士后招聘", "employer_name": "", "employer_evidence": source["monitor_url"], "stock_code": "", "exchange": ""}
                break
    if employer is None:
        return None, "employer_group_unverified"
    norm = lambda value: re.sub(r"\s+", "", value).casefold()
    title = record.get("title", "").rsplit(" - ", 1)[0]
    if not title or norm(title) not in norm(heading):
        return None, "notice_identity_unverified"
    if any(term in norm(body) for term in ("报名已截止", "报名已结束", "招聘已结束", "招聘已截止", "停止报名", "取消招聘", "报名通道已关闭", "招聘公告作废", "拟录用公示", "录用结果公示")):
        return None, "closed_or_cancelled"
    if any(term in norm(body) for term in ("applicationsclosed", "applicationsarenowclosed", "applicationperiodhasended", "positionisnolongeravailable", "jobisnolongeravailable", "recruitmentclosed", "requisitionclosed", "positionfilled", "nolongeracceptingapplications")):
        return None, "closed_or_cancelled"
    if not (classify(body, config) and has_target_city_evidence(body, config) and is_role_notice(body, config)):
        return None, "official_scope_unverified"
    periods = set()
    english_period = re.compile(r"(?:application period|application dates|application window)\s*[:：]?\s*" + DATE_PATTERN + r"\s*(?:to|through|–|—|~)\s*" + DATE_PATTERN, re.I)
    for match in PERIOD_PATTERN.findall(body) + english_period.findall(body):
        try:
            start = datetime(*map(int, match[:3])).date()
            end = datetime(*map(int, match[3:])).date()
            if start < end:
                periods.add((start, end))
        except ValueError:
            pass
    if len(periods) != 1:
        return None, "application_period_unverified"
    start, end = next(iter(periods))
    today = now.astimezone(timezone(timedelta(hours=8))).date()
    # Boundary days are not published without a verified exact cutoff time.
    if not start < today < end:
        return None, "outside_unambiguous_application_period"
    tags = classify(body, config)
    priority = research_priority(body, config)
    result = dict(record, **employer, industry_tags=tags, research_priority=priority, match_score=relevance_score(body, tags))
    annotate_recruitment(result, body, config, now)
    result.update(requirement_evidence=notice_excerpt(body, config), personal_review_status="UNVERIFIED",
                  official_notice_url=final_url, application_start=start.isoformat(),
                  application_deadline=end.isoformat(), verified_at=now.isoformat(timespec="seconds"),
                  recruitment_status="ANNOUNCED_OPEN",
                  display_group="postdoc" if postdoc else ("campus" if result["campus_priority"] else "other"),
                  timing_note="已核验官方公告，当前处于明确报名期内；网申系统实时可用性仍以招聘方为准。")
    # Recheck the curated role on every fetch; never inherit an old positive flag.
    result.update(match_reviewed_role(result, body, config))
    return result, "announced_open"


def gather(config: dict, now: datetime | None = None) -> tuple[dict, dict]:
    now = now or datetime.now(timezone.utc)
    jobs: dict[str, dict] = {}
    engines = ("google",)
    queries = list(dict.fromkeys(config["queries"] + config.get("campus_queries", []) + config.get("public_source_queries", []) + config.get("postdoc_queries", [])))
    report = {"queries_total": len(queries) * len(engines), "queries_succeeded": 0, "errors": [], "accepted": 0, "discarded_or_irrelevant": 0, "sample_publishers": []}
    for engine in engines:
      for query in queries:
        try:
            # Request the actual extended search window, not just a longer local retention period.
            search_query = f"{query} when:{config['lookback_days']}d"
            root = ET.fromstring(fetch_feed(search_query, engine))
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
                if (item.get("id") and tags and has_target_city_evidence(text, config)
                        and is_role_notice(text, config)
                        and host_matches(item.get("publisher_domain", ""), allowed)
                        and (not item.get("publication_date") or item["publication_date"] >= cutoff)):
                    item = dict(item, industry_tags=tags, research_priority=research_priority(text, config), match_score=relevance_score(text, tags))
                    jobs.setdefault(item["id"], annotate_recruitment(item, text, config, now))
        except Exception:
            report["errors"].append({"query": "previous-data-merge", "error": "PreviousDataUnreadable"})

    # Recheck every discovered and previously published notice on every run.
    # Non-active or unverifiable records stay in the private run evidence, not the public feed.
    active = []
    report["notice_checks"] = []
    for item in jobs.values():
        verified, reason = verify_active_notice(item, config, now)
        report["notice_checks"].append({"title": item.get("title"), "publication_date": item.get("publication_date"), "discovery_url": item.get("discovery_url"), "reason": reason})
        if verified:
            active.append(verified)
    records = sorted(active, key=lambda x: (x.get("campus_priority", False), x.get("research_priority", 1), x.get("publication_date", ""), x.get("match_score", 0)), reverse=True)
    report["discovered_candidates"] = len(jobs)
    report["accepted"] = len(records)
    report["postdoc_count"] = sum(item.get("display_group") == "postdoc" for item in records)
    report["group_counts"] = {group["id"]: sum(item.get("employer_group") == group["id"] for item in records) for group in config.get("employer_groups", [])}
    data = {
        "generated_at": now.isoformat(timespec="seconds"),
        "location_priority": config.get("generated_for", "广东省广州市"),
        "selection_standard_version": config.get("selection_standard", {}).get("version", ""),
        "review_scope": "公告级核验，非个人适配确认",
        "profile_basis": config.get("profile_basis", {}),
        "lookback_days": config["lookback_days"],
        "recent_days": config.get("recent_days", 45),
        "campus_queries_total": len(config.get("campus_queries", [])),
        "source_policy": "近一年检索仅用于发现候选；公开岗位必须通过官方原公告身份、报名期及关闭信号核验；未核实与过期公告不发布。",
        "queries_succeeded": report["queries_succeeded"],
        "queries_total": report["queries_total"],
        "group_counts": report["group_counts"],
        "postdoc_count": report["postdoc_count"],
        "jobs": records,
    }
    return data, report


def check_plan_channels(plans: dict, now: datetime) -> dict:
    """Check known plan channels daily. A reachable page is not an active vacancy."""
    checks = {}
    cache = {}
    for plan in plans["records"]:
        url = plan["monitor_url"]
        host = urlparse(url).hostname
        key = (url, tuple(plan["markers"]))
        if key not in cache:
            try:
                if not host or urlparse(url).scheme != "https":
                    raise ValueError("invalid plan source")
                _, heading, body = fetch_official_notice(url, {"official_domains": [host.removeprefix("www.")]})
                norm = lambda text: re.sub(r"\s+", "", text).casefold()
                combined = norm(heading + " " + body)
                state = "SOURCE_VISIBLE" if all(norm(marker) in combined for marker in plan["markers"]) else "MANUAL_REVIEW_REQUIRED"
                # Content fingerprint is an alert for review, not a new plan or vacancy.
                digest = hashlib.sha256(combined.encode("utf-8")).hexdigest()
                cache[key] = {"state": state, "content_sha256": digest}
            except Exception as exc:
                cache[key] = {"state": "SOURCE_UNREADABLE", "error": type(exc).__name__}
        checks[plan["id"]] = dict(cache[key], checked_at=now.isoformat(timespec="seconds"))
    return checks


class RecruitmentLinks(HTMLParser):
    """Collect public article links from an employer's own recruitment directory."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.links = []
        self.href = None
        self.parts = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.parts = []

    def handle_data(self, data):
        if self.href:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "a" and self.href:
            self.links.append((self.href, " ".join(self.parts).strip()))
            self.href = None


def discover_wechat_articles(channel: dict) -> list[dict]:
    """Only trust links actually published by the registered employer directory.
    This establishes provenance, not current application status.
    """
    url = channel["url"]
    host = urlparse(url).hostname or ""
    if urlparse(url).scheme != "https" or not host:
        raise ValueError("invalid source")
    with urlopen(Request(url, headers={"User-Agent": USER_AGENT}), timeout=15) as response:
        final = response.geturl()
        if urlparse(final).scheme != "https" or not host_matches(urlparse(final).hostname or "", [host.removeprefix("www.")]):
            raise ValueError("directory redirected outside registered source")
        raw = response.read(2_000_001)
        if len(raw) > 2_000_000 or response.headers.get_content_type() != "text/html":
            raise ValueError("unsupported directory")
        charset = response.headers.get_content_charset()
    parser = RecruitmentLinks()
    try:
        decoded = raw.decode(charset or "utf-8", errors="strict")
    except UnicodeDecodeError:
        decoded = raw.decode("gb18030", errors="strict")
    parser.feed(decoded)
    results = {}
    for href, title in parser.links:
        article = urljoin(final, href)
        parsed = urlparse(article)
        if parsed.scheme == "https" and parsed.hostname == "mp.weixin.qq.com" and parsed.path.startswith("/s") and any(word in title for word in ("招聘", "校招", "人才", "招募")):
            results[article] = {"title": title, "article_url": article, "source_url": final, "status": "UNVERIFIED_ACTIVE"}
    return list(results.values())


def check_public_sources(plans: dict, now: datetime) -> tuple[dict, dict]:
    channels = plans.get("public_source_channels", [])
    checks = check_plan_channels({"records": [
        {"id": x["id"], "monitor_url": x["url"], "markers": x["markers"]} for x in channels
    ]}, now)
    evidence = {}
    for channel in channels:
        if channel.get("discover_wechat"):
            try:
                links = discover_wechat_articles(channel)
                checks[channel["id"]]["article_count"] = len(links)
                evidence[channel["id"]] = links
            except Exception as exc:
                checks[channel["id"]]["article_discovery_error"] = type(exc).__name__
    return checks, evidence


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    if args.dry_run == args.apply:
        parser.error("choose exactly one of --dry-run or --apply")
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    plans = json.loads(PLAN_DATA.read_text(encoding="utf-8"))
    config["public_source_queries"] = [x["query"] for x in plans.get("public_source_channels", []) if x.get("query")]
    config["reviewed_position_evidence"] = plans.get("position_evidence", [])
    data, report = gather(config)
    checks = check_plan_channels(plans, datetime.now(timezone.utc))
    postdoc_checks = check_plan_channels({"records": config.get("postdoc_sources", [])}, datetime.now(timezone.utc))
    data["postdoc_source_checks"] = postdoc_checks
    report["postdoc_source_checks"] = postdoc_checks
    previous_data = json.loads(OUTPUT.read_text(encoding="utf-8")) if OUTPUT.exists() else {}
    position_checks = check_plan_channels({"records": [
        {"id": row["id"], "monitor_url": row["source_url"], "markers": row.get("source_markers", [row["position"]])}
        for row in plans.get("position_evidence", [])
    ]}, datetime.now(timezone.utc))
    for role_id, check in position_checks.items():
        old_hash = previous_data.get("position_evidence_checks", {}).get(role_id, {}).get("content_sha256")
        new_hash = check.get("content_sha256")
        check["changed"] = bool(old_hash and new_hash and old_hash != new_hash)
    data["position_evidence_checks"] = position_checks
    report["position_evidence_checks"] = position_checks
    previous = previous_data.get("plan_channel_checks", {})
    for plan_id, check in checks.items():
        old_hash = previous.get(plan_id, {}).get("content_sha256")
        new_hash = check.get("content_sha256")
        check["changed"] = bool(old_hash and new_hash and old_hash != new_hash)
    data["plan_channel_checks"] = checks
    report["plan_channel_checks"] = checks
    public_checks, article_evidence = check_public_sources(plans, datetime.now(timezone.utc))
    # Preserve link hashes (not historical article URLs) in public feed for change detection.
    for channel_id, check in public_checks.items():
        old = previous_data.get("public_source_checks", {}).get(channel_id, {})
        old_hash = old.get("content_sha256")
        new_hash = check.get("content_sha256")
        check["changed"] = bool(old_hash and new_hash and old_hash != new_hash)
        if channel_id in article_evidence:
            hashes = sorted(hashlib.sha256(item["article_url"].encode("utf-8")).hexdigest() for item in article_evidence[channel_id])
            check["article_hashes"] = hashes
            check["new_article_count"] = len(set(hashes) - set(old.get("article_hashes", []))) if "article_hashes" in old else 0
        elif "article_hashes" in old:
            check["article_hashes"] = old["article_hashes"]
    data["public_source_checks"] = public_checks
    report["public_source_checks"] = public_checks
    report["public_wechat_article_evidence"] = article_evidence
    REPORT.write_text(json.dumps({"report": report, "data": data}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.apply:
        OUTPUT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"Updated {OUTPUT.relative_to(ROOT)} with {len(data['jobs'])} candidate(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
