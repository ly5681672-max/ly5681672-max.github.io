#!/usr/bin/env python3
"""Weekly public alumni discovery. Evidence, not an employment inference.
Reuse the career API ledger/cache; never send personal names to the paid API.
Only explicit official alumni table rows can become cases automatically.
Unstructured pages remain source leads for independent review.
"""
import argparse
import hashlib
import json
import os
import re
from datetime import timedelta
from pathlib import Path
from urllib.parse import urljoin, urlsplit
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup
from career_api_budget import Budget, BudgetBlocked, cached_json, clock, publish_summary
from career_weekly_ingest import canonical_url, norm, save
from sync_career_calendar import sync

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data"
REPORT = ROOT / "career-alumni-discovery-report.json"
CITIES = ("广州", "深圳", "佛山", "东莞", "惠州", "中山", "珠海", "江门", "肇庆", "汕头", "湛江", "茂名", "清远", "韶关", "潮州", "揭阳", "汕尾", "河源", "梅州", "阳江", "云浮")
FIELDS = {
    "training": ("培养类型", "学历", "学位", "学生类别", "degree"),
    "year": ("毕业年份", "毕业时间", "毕业年", "graduation year"),
    "employer": ("就业单位", "工作单位", "就职单位", "employer"),
    "city": ("工作地点", "工作城市", "就业城市", "city", "work location"),
    "department": ("研发部门", "工作部门", "department"),
    "role": ("工作岗位", "岗位", "职位", "position", "job title"),
    "work_content": ("工作内容", "岗位职责", "研发职责", "research duties"),
    "employment_type": ("就业性质", "用工性质", "聘用性质", "employment type"),
    "ownership": ("单位性质", "企业性质", "ownership"),
    "advisor": ("导师", "指导教师", "advisor"),
}
TECH = re.compile(r"热催化|多相催化|工业催化|催化剂|反应动力学|微观动力学|计算化学|计算材料|分子模拟|第一性原理|密度泛函|DFT|VASP|SISSO|AI4S|机器学习.{0,12}(?:催化|材料|化学)|催化.{0,12}(?:机器学习|人工智能)", re.I)
EXCLUDED = re.compile(r"电催化|电化学|电解水|电极催化|\b(?:HER|OER|ORR)\b|博士后|博后|postdoc|销售|经理|生产管理|普通检测|制图", re.I)
ALUMNI = re.compile(r"毕业生|毕业去向|就业去向|离组成员|历届成员|往届成员|校友|alumni|former members|graduate destinations", re.I)
LINK = re.compile(r"毕业|校友|成员|团队|alumni|members|people|graduates", re.I)
EMPLOYER = re.compile(r"公司|集团|研究院|研究所|实验室|中心|科技|Co\.|Ltd\.|Inc\.|Corporation|Laboratory|Institute", re.I)
UA = "CareerAlumniWatch/1.0"
MAX_SEARCH = 4
MAX_FETCH = 2

def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))

def host(url):
    return urlsplit(url).hostname or ""

def approved(url, domains):
    u = canonical_url(url)
    if not u:
        return False
    p = urlsplit(u)
    try:
        if p.port not in (None, 443):
            return False
    except ValueError:
        return False
    return any(host(u) == d or host(u).endswith("." + d) for d in domains if d)

def clean(text):
    return re.sub(r"\s+", " ", text or "").strip()

def normalized_header(text):
    return clean(text).casefold().replace("：", "").replace(":", "")

def extract_tables(soup, group, url, now):
    """Only complete single-row facts, with explicit field headers and advisor attribution.
    No combining facts across students, no guessing a city from company name.
    """
    result = []
    for table in soup.find_all("table"):
        headers = {}
        for tr in table.find_all("tr"):
            cells = tr.find_all(["td", "th"], recursive=False)
            if not cells or any(c.get("rowspan", "1") != "1" or c.get("colspan", "1") != "1" for c in cells):
                headers = {}
                continue
            values = [clean(c.get_text(" ", strip=True)) for c in cells]
            mapping = {k: i for i, h in enumerate(values) for k, names in FIELDS.items() if normalized_header(h) in names}
            required = {"training", "year", "employer", "city"}
            if required <= mapping.keys():
                headers = mapping
                continue
            if not headers or max(headers.values()) >= len(values):
                continue
            fields = {k: values[i] for k, i in headers.items()}
            # Explicit advisor in same row, or a curated group alumni URL (not a faculty bio).
            if fields.get("advisor") != group["name"] and canonical_url(url) != canonical_url(group.get("alumni_url", "")):
                continue
            row = make_case(fields, group, url, now)
            if row:
                result.append(row)
    return result

def make_case(fields, group, url, now):
    training = fields.get("training", "")
    if training.casefold() not in ("博士", "博士研究生", "博士毕业", "博士学位", "phd", "ph.d.", "doctoral"):
        return None
    m = re.fullmatch(r"(20\d{2})(?:年(?:\d{1,2}月)?|[./-]\d{1,2})?", fields.get("year", ""))
    if not m:
        return None
    year = int(m[1])
    if not now.year - 5 <= year <= now.year:
        return None
    city_field = fields.get("city", "")
    # Only an explicit, unambiguous city cell.
    city = next((c for c in CITIES if city_field in (c, c+"市", "广东"+c, "广东省"+c, "广东省"+c+"市")), None)
    employer = fields.get("employer", "")
    if not city or not EMPLOYER.search(employer) or len(employer) > 100:
        return None
    role = fields.get("role", "")
    duty = fields.get("work_content", "")
    employment = fields.get("employment_type", "")
    department = fields.get("department", "")
    if EXCLUDED.search(" ".join((role, duty, employment, employer))):
        return None
    if any(len(x) > 240 for x in (role, duty, department, employment)):
        return None
    verified = bool(role and department and TECH.search(duty) and employment in ("正式", "正式就业", "正式员工", "正式研发岗", "劳动合同", "正式职工"))
    fit = "公开去向原文明确相关研发职责" if verified else "博士就业去向有明确记录；研发职责及用工性质须进一步核实"
    key = "|".join((group["id"], norm(employer), city, str(year), norm(role)))
    return dict(id="alumni-auto-"+hashlib.sha256(key.encode()).hexdigest()[:18], group_id=group["id"],
                training="博士毕业", year=year, employer=employer, city=city,
                department=department, role=role, work_content=duty, employment_type=employment,
                ownership=fields.get("ownership", ""), fit=fit, source_url=url, corroboration_url="",
                checked_on=now.date().isoformat(), recruitment_url="", tier="verified" if verified else "lead",
                kind="历史就业", status="公开去向已核实；不代表当前任职或在招" if verified else "去向有原文；职责及现状待核实")

class Direct:
    """Public reads only, no credentials, bounded requests, robots respected."""
    def __init__(self, domains):
        self.domains = domains
        self.session = requests.Session()
        self.session.headers["User-Agent"] = UA
        self.robots = {}

    def raw(self, url, limit, check_robots=False):
        for _ in range(3):
            if not approved(url, self.domains):
                raise ValueError("non-allowlisted URL")
            if check_robots and not self.allowed(url):
                raise ValueError("robots disallowed")
            with self.session.get(url, timeout=(6, 12), allow_redirects=False, stream=True) as response:
                if response.is_redirect:
                    url = urljoin(url, response.headers.get("Location", ""))
                    continue
                response.raise_for_status()
                data = bytearray()
                for chunk in response.iter_content(16384):
                    data.extend(chunk)
                    if len(data) > limit:
                        raise ValueError("page too large")
                return url, bytes(data), response.headers.get("Content-Type", "")
        raise ValueError("too many redirects")

    def allowed(self, url):
        origin = "https://" + host(url)
        if origin not in self.robots:
            parser = RobotFileParser()
            try:
                _, body, _ = self.raw(origin+"/robots.txt", 150000)
                parser.parse(body.decode("utf-8", "replace").splitlines())
            except requests.HTTPError as exc:
                if exc.response is None or exc.response.status_code not in (404, 410):
                    raise
                parser.parse([])
            self.robots[origin] = parser
        return self.robots[origin].can_fetch(UA, url)

    def read(self, url):
        if not self.allowed(url):
            raise ValueError("robots disallowed")
        final, body, content_type = self.raw(url, 2_000_000, check_robots=True)
        if not self.allowed(final) or "html" not in content_type.lower():
            raise ValueError("unsupported or disallowed page")
        return canonical_url(final), BeautifulSoup(body, "html.parser")

def relevant(soup, group, url):
    # Only a bounded paragraph/row with explicit advisor or curated alumni page.
    curated = canonical_url(url) == canonical_url(group.get("alumni_url", "")) or url in group.get("alumni_profile_urls", [])
    for el in soup.select("p, tr, li"):
        s = clean(el.get_text(" ", strip=True))
        if 12 <= len(s) <= 650 and (curated or group["name"] in s) and (
            re.search(r"博士|PhD|Ph\.D\.", s, re.I) and any(c in s for c in CITIES)
            and re.search(r"就业|入职|就职|任职|工作单位|employed|joined|employer", s, re.I)
            and not EXCLUDED.search(s)
        ):
            return True
    return False

def inspect_page(reader, group, url, now):
    final, soup = reader.read(url)
    cases = extract_tables(soup, group, final, now)
    links = []
    for a in soup.select("a[href]"):
        href = canonical_url(urljoin(final, a.get("href", "")))
        label = clean(a.get_text(" ", strip=True))
        if href and href != final and approved(href, reader.domains) and host(href) == host(final) and LINK.search(label) and href not in links:
            links.append(href)
    return final, cases, relevant(soup, group, final), links[:3]

def queries(group):
    return [
        f'{group["name"]} {group["institution"]} 课题组 博士毕业生 就业去向 广东 广州 深圳 研发',
        f'{group["name"]} 博士毕业 校友 入职 广东 东莞 惠州 佛山 计算化学 催化剂',
    ]

def merge_cases(data, cases):
    existing = {r["id"]: r for r in data["destinations"]}
    added = 0
    for row in cases:
        # Match an existing cohort/firm/location/role independently of generated ID.
        old = existing.get(row["id"])
        if old and old.get("tier") == "lead" and row["tier"] == "verified" and old["id"].startswith("alumni-auto-"):
            old.update(row)
            continue
        if row["id"] in existing or any(
            r.get("group_id") == row["group_id"] and norm(r.get("employer")) == norm(row["employer"])
            and r.get("year") == row["year"] and r.get("city") == row["city"] and (not r.get("role") or not row.get("role") or norm(r["role"]) == norm(row["role"]))
            for r in existing.values()
        ):
            continue
        data["destinations"].append(row)
        existing[row["id"]] = row
        added += 1
    return added

def link_targets(data, targets, plans, config):
    """Only verified cases plus explicit ownership class can add a new target.
    Otherwise preserve an employment reference, not a guessed employer classification.
    Existing targets are linked by exact legal name.
    """
    by_name = {norm(u["name"]): u for u in targets["units"]}
    added = []
    for row in data["destinations"]:
        if row.get("tier") != "verified" or not row.get("id", "").startswith("alumni-auto-"):
            continue
        match = by_name.get(norm(row["employer"]))
        if match:
            row["unit_id"] = match["id"]
            recruitment = next((x.get("url") for x in match.get("sources", []) if "招聘" in x.get("label", "") or "校招" in x.get("label", "")), "")
            if recruitment:
                row["recruitment_url"] = recruitment
            continue
        ownership = row.get("ownership", "")
        classes = {"央企":"soe", "中央企业":"soe", "国企":"soe", "国有企业":"soe", "省属国企":"soe", "市属国企":"soe", "上市公司":"listed", "外资企业":"foreign"}
        category = classes.get(ownership)
        if not category:
            continue
        uid = "alumni-unit-"+hashlib.sha256(norm(row["employer"]).encode()).hexdigest()[:16]
        unit = dict(id=uid, name=row["employer"], ownership=ownership, location=row["city"],
                    focus=[row["work_content"]], watch_roles=[row["role"]],
                    fit="公开博士历史就业表明确研发职责；当前招聘及岗位条件另行核实。",
                    status="TARGET_WATCH", sources=[{"label":"博士就业原文（历史证据）","url":row["source_url"]}],
                    evidence_note="同一官方表格明示单位、地点、职责、用工及单位性质；不代表当前在招。",
                    research_priority=2, group=category, institute_type="企业研发单位（历史去向）",
                    watch_rank=max((u.get("watch_rank", 0) or 0 for u in targets["units"]), default=0)+1)
        targets["units"].append(unit)
        by_name[norm(unit["name"])] = unit
        row["unit_id"] = uid
        added.append(uid)
    if added:
        sync(plans, targets, config)
    return added

def run(force=False):
    now = clock()
    if now.weekday() != 0 and not force:
        print("Alumni discovery: weekly schedule not due")
        return 0
    data, config, targets, plans = (load(n) for n in ("career_alumni_watch.json", "career_job_sources.json", "career_target_units.json", "career_recruitment_plans.json"))
    groups = data["groups"]
    domains = set(config.get("official_domains", []))
    domains.update(("edu.cn", "ac.cn", "cas.cn"))
    domains.update(host(g[k]) for g in groups + data.get("reference_groups", []) for k in ("source_url","alumni_url") if g.get(k))
    reader = Direct(domains)
    budget = Budget()
    key = os.getenv("DEEPSEEK_API_KEY", "").strip()
    session = requests.Session()
    session.headers.update({"Authorization": "Bearer "+key, "Content-Type":"application/json"})
    report = {"checked_on": now.date().isoformat(), "groups": [], "search_attempts":0, "fetch_attempts":0,
              "new_cases":0, "new_target_units":[], "status":"PARTIAL"}
    cases, candidates, unresolved = [], [], []
    for g in groups:
        record = {"group_id":g["id"], "pages":[], "searches":[], "case_count":0}
        report["groups"].append(record)
        seeds = list(dict.fromkeys(g[k] for k in ("alumni_url","source_url") if g.get(k)))
        profiles = g.get("alumni_profile_urls", [])
        if profiles:
            offset = int(data.get("automation", {}).get("cursor", 0)) % len(profiles)
            seeds += (profiles[offset:] + profiles[:offset])[:4]
        queue = list(seeds)
        seen = set()
        while queue and len(seen) < (6 if profiles else 4):
            url = queue.pop(0)
            if url in seen:
                continue
            seen.add(url)
            try:
                final, rows, hint, links = inspect_page(reader, g, url, now)
                record["pages"].append({"url":final,"status":"READ","rows":len(rows)})
                cases.extend(rows)
                record["case_count"] += len(rows)
                if hint and not rows:
                    candidates.append({"group_id":g["id"],"source_url":final,"status":"原文已读；同段存在博士广东就业线索，尚未完成岗位核验"})
                queue.extend(u for u in links if u not in seen)
            except Exception as exc:
                record["pages"].append({"url":url,"status":"UNREADABLE","error":type(exc).__name__})
        if record["case_count"] == 0:
            unresolved.append((g, record))
    # Round-robin four unresolved teams per week, preserving existing shared daily/monthly limits.
    cursor = int(data.get("automation", {}).get("cursor", 0))
    ordered = unresolved[cursor % len(unresolved):]+unresolved[:cursor % len(unresolved)] if unresolved else []
    for g, record in ordered[:MAX_SEARCH]:
        if not key:
            record["searches"].append({"status":"MISSING_API_KEY"})
            continue
        query = queries(g)[(cursor // max(1, len(unresolved))) % 2]
        try:
            report["search_attempts"] += 1
            response = cached_json(budget, session, "search", {"query":query,"count":8,"need_content":False}, 60, days=7)
            found = response.get("results", [])
            record["searches"].append({"status":"OK","count":len(found)})
            # No snippets, names or result titles published. Search hits are not employment evidence.
            scored = sorted(found, key=lambda r: (
                any(c in (r.get("title") or "") for c in CITIES),
                bool(ALUMNI.search(r.get("title") or "")),
                g["name"] in (r.get("title") or "")), reverse=True)
            for hit in scored[:3]:
                url = canonical_url(hit.get("url") or "")
                if not url:
                    continue
                if approved(url, domains):
                    try:
                        final, rows, hint, _ = inspect_page(reader, g, url, now)
                        record["pages"].append({"url":final,"status":"READ","rows":len(rows)})
                        cases.extend(rows)
                        record["case_count"] += len(rows)
                        if hint and not rows:
                            candidates.append({"group_id":g["id"],"source_url":final,"status":"原文已读；博士广东就业线索待核验"})
                        continue
                    except Exception as exc:
                        record["pages"].append({"url":url,"status":"UNREADABLE","error":type(exc).__name__})
                # DeepSeek Fetch fallback reads only approved public sources and not explicit robots denials.
                # Provider-only read is never sufficient to verify a destination.
                if report["fetch_attempts"] < MAX_FETCH and approved(url, domains):
                    try:
                        if reader.allowed(url):
                            report["fetch_attempts"] += 1
                            payload = cached_json(budget, session, "fetch", {"url":url}, 90, days=30)
                            body = payload.get("content") or ""
                            if len(body) >= 300 and g["name"] in body and any(c in body for c in CITIES) and ALUMNI.search(body):
                                candidates.append({"group_id":g["id"],"source_url":url,"status":"DeepSeek 补充回读；须独立核实原文，非就业事实"})
                    except Exception as exc:
                        record["pages"].append({"url":url,"status":"FALLBACK_FAILED","error":type(exc).__name__})
                # Unknown source stays in diagnostic report, not site data.
                if not approved(url, domains):
                    record["pages"].append({"url":url,"status":"UNVERIFIED_DOMAIN"})
        except (BudgetBlocked, requests.RequestException, ValueError) as exc:
            record["searches"].append({"status":"FAILED_OR_BUDGET_BLOCKED","error":type(exc).__name__})
    report["new_cases"] = merge_cases(data, cases)
    report["new_target_units"] = link_targets(data, targets, plans, config)
    # Retain discovered sources across runs; dedup independently of run date.
    source_map = {(x["group_id"],x["source_url"]):x for x in data.get("discovery_sources", [])}
    for item in candidates:
        source_map[(item["group_id"], item["source_url"])] = item
    data["discovery_sources"] = list(source_map.values())[-40:]
    for g, rec in zip(groups, report["groups"]):
        reads = sum(p["status"] == "READ" for p in rec["pages"])
        searched = any(x["status"] == "OK" for x in rec["searches"])
        g["status"] = f"本轮回读 {reads} 个来源；发现 {rec['case_count']} 条结构化去向记录" if reads or searched else "本轮来源未成功回读，不能判断是否存在广东去向"
    report["status"] = "EVIDENCE_READ" if any(p["status"]=="READ" for r in report["groups"] for p in r["pages"]) else "NO_DIRECT_SOURCE_READ"
    data["checked_on"] = now.date().isoformat()
    data["automation"] = {"cursor":cursor+MAX_SEARCH,"checked_on":data["checked_on"],"status":report["status"],
                          "groups_checked":len(groups),"direct_pages_read":sum(p["status"]=="READ" for r in report["groups"] for p in r["pages"]),
                          "search_queries_succeeded":sum(s["status"]=="OK" for r in report["groups"] for s in r["searches"]),
                          "new_cases":report["new_cases"],"new_targets":len(report["new_target_units"])}
    report["api_usage"] = budget.summary("OK" if report["status"]=="EVIDENCE_READ" else "NO_DIRECT_SOURCE_READ")
    data["automation"]["api_status"] = report["api_usage"]["status"]
    data["automation"]["api_attempts"] = budget.attempts
    publish_summary(report["api_usage"])
    save(DATA/"career_alumni_watch.json", data)
    if report["new_target_units"]:
        save(DATA/"career_target_units.json", targets)
        save(DATA/"career_recruitment_plans.json", plans)
    save(REPORT, report)
    print(json.dumps(data["automation"],ensure_ascii=False))
    return 0 if report["status"]=="EVIDENCE_READ" else 2

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    raise SystemExit(run(args.force))
