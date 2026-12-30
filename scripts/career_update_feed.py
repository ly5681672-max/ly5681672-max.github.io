#!/usr/bin/env python3
"""Build the public career change feed from committed, allow-listed career data.
No network, AI, private records, secrets, or writes to recruitment sources.
"""
import argparse
import hashlib
import json
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

OP = "/career-opportunities/#"
PL = "/career-planning/#"
NT = "/career-notifications/#"
FILES = {
    name: "_data/" + name + ".json"
    for name in ("career_job_updates", "career_recruitment_plans", "career_target_units",
                 "career_counselor_jobs", "career_job_sources", "career_interview",
                 "career_notifications", "career_featured_watch", "career_alumni_watch")
}
FILES["tracking"] = "_includes/career-tracking-notes.md"
FALLBACK = {
    "jobs": OP + "career-workbench-jobs", "archive": OP + "career-workbench-archive",
    "enterprises": OP + "career-workbench-enterprises", "calendar": OP + "career-application-calendar",
    "counselor": PL + "career-counselor", "prepare": PL + "career-interview",
    "tracking": PL + "career-tracking-notes", "rules": PL + "career-selection-standard",
    "notices": "/career-notifications/", "alumni": PL + "career-alumni-watch",
}
FIELDS = {
    "job": {
        "岗位": "position title matched_position", "招聘状态": "status recruitment_status",
        "报名开始": "application_start", "截止日期": "application_deadline deadline_time",
        "学历与资格": "degree education_requirement eligibility recruitment_cohort",
        "工作地点": "location", "专业匹配": "professional_fit_verified fit_evidence_quote grade fit_summary match reaction_fit method_fit overlap_level scope_verdict",
        "科研职责": "demand technical_basis deliverable", "待遇与发展": "salary growth compensation_check",
        "后续核验": "next_question gap review_track review_class",
        "来源": "source_url official_notice_url", "个人优势": "personal_advantage",
    },
    "active": {"招聘状态": "recruitment_status", "报名开始": "application_start",
               "截止日期": "application_deadline", "专业匹配": "professional_fit_verified fit_evidence_quote",
               "岗位": "matched_position title", "工作地点": "location", "来源": "official_notice_url",
               "个人优势": "personal_advantage", "招聘单位": "employer_name"},
    "unit": {"单位名称": "name", "性质与地点": "ownership location institute_type group",
             "研究方向": "focus", "跟踪岗位": "watch_roles", "匹配依据": "fit evidence_note",
             "状态": "status", "来源": "sources", "优先级": "watch_rank research_priority"},
    "feature": {"重点关注岗位": "position job_type recruitment_cohort",
                "匹配依据": "fit match_type", "核验结论": "verification",
                "关注等级": "priority rank", "来源": "source_url"},
    "calendar": {"报名开始": "application_start", "截止日期": "application_deadline deadline_time",
                 "公告日期": "publication_date", "宣讲日期": "event_date", "批次": "cohort batch",
                 "日期证据": "note source_url publication_source_url deadline_time_source_url event_source_url"},
    "counselor": {"岗位": "position employer", "招聘状态": "status", "截止日期": "application_deadline",
                  "公告日期": "published_date", "任职要求": "education major political_requirement age_requirement student_leadership_requirement",
                  "地点与聘用": "city location_detail employment_type", "个人适配": "profile_fit risk",
                  "申请方式": "application_method application_instruction", "后续核验": "next_action", "来源": "source_url"},
    "school": {"机构": "name city", "跟踪优先级": "priority", "跟踪依据": "reason official_source"},
    "interview": {"主题": "topic category employer role kind", "准备题目": "question",
                  "答案与追问": "answer followups", "准备依据": "intent personal boundary sources"},
    "plan": {"招聘状态": "status", "批次与时间": "kind cycle", "招聘范围": "scope roles",
             "匹配依据": "fit", "来源": "evidence_url monitor_url", "后续核验": "next_action"},
    "postdoc": {"研究方向": "direction", "招聘状态": "status", "地点与来源": "location monitor_url"},
}
VALUE_LABELS = {"招聘状态", "状态", "报名开始", "截止日期", "公告日期", "宣讲日期", "批次与时间", "关注等级"}
# Dates from a repeated search/check are not content changes. Source nested metadata is ignored too.
VOLATILE = {"checked_on", "checked_at", "reviewed_on", "reviewed_at", "verified_at", "updated_at", "updated_on",
            "generated_at", "last_checked", "last_checked_at", "fetched_at", "retrieved_at"}
def norm(value):
    if isinstance(value, dict):
        return {k: norm(v) for k, v in sorted(value.items()) if k not in VOLATILE}
    if isinstance(value, list):
        return [norm(v) for v in value]
    if isinstance(value, str):
        return " ".join(value.split())
    return value

def rowvals(row, mapping):
    result = {}
    for label, keys in mapping.items():
        value = {k: norm(row[k]) for k in keys.split() if k in row and row[k] not in (None, "", [], {})}
        if value:
            result[label] = value
    return result

def short(s, length=100):
    s = " ".join(str(s or "").split())
    return s if len(s) <= length else s[:length - 1] + "…"

def rows(data):
    result = {}
    def add(key, title, modules, url, vals, aliases=()):
        if not key or not vals:
            return
        if key in result:
            old = result[key]
            old["modules"] = sorted(set(old["modules"] + list(modules)))
            old["values"].update(vals)
            old["aliases"] = sorted(set(old["aliases"] + list(aliases)))
        else:
            result[key] = {"title": short(title, 180), "modules": list(modules), "url": url,
                           "values": vals, "aliases": list(aliases)}
    plans = data.get("career_recruitment_plans", {})
    targets = data.get("career_target_units", {})
    units = {x["id"]: x for x in targets.get("units", []) if x.get("id")}
    rolemap = {}
    for row in plans.get("position_evidence", []):
        rid = row.get("id")
        if not rid:
            continue
        rolemap[(row.get("unit_id"), norm(row.get("position")))] = rid
        add("job:" + rid, f'{row.get("unit", "")} · {row.get("position", "")}', ["jobs", "archive"],
            OP + "position-" + rid, rowvals(row, FIELDS["job"]), ["position-" + rid, "consider-" + rid, "priority-" + rid])
    for row in data.get("career_job_updates", {}).get("jobs", []):
        rid = row.get("id")
        if not rid or row.get("recruitment_status") != "ANNOUNCED_OPEN" or row.get("professional_fit_verified") is not True:
            continue
        linkid = row.get("matched_role_id")
        key = "job:" + str(linkid or rid)
        name = row.get("employer_name") or row.get("publisher") or ""
        title = row.get("matched_position") or row.get("title") or ""
        v = {"公告" + k: val for k, val in rowvals(row, FIELDS["active"]).items()}
        add(key, f"{name} · {title}", ["jobs", "archive"], OP + "job-" + rid, v, ["job-" + rid])
    for row in data.get("career_featured_watch", {}).get("entries", []):
        uid = row.get("unit_id")
        if not uid:
            continue
        rid = rolemap.get((uid, norm(row.get("position"))))
        # Exact linked source/role only: never merge two different roles merely by employer.
        key = "job:" + rid if rid else "feature:" + uid
        add(key, f'{units.get(uid, {}).get("name", uid)} · {row.get("position", "")}', ["jobs", "archive"],
            OP + "featured-" + uid, {"关注" + k: v for k, v in rowvals(row, FIELDS["feature"]).items()}, ["featured-" + uid])
    for uid, row in units.items():
        add("unit:" + uid, row.get("name", uid), ["enterprises"], OP + "career-unit-" + uid,
            rowvals(row, FIELDS["unit"]), ["unit:" + uid, "career-unit-" + uid, "institute-" + uid])
    for company in plans.get("annual_application_calendar", {}).get("companies", []):
        cid = company.get("id")
        if not cid:
            continue
        for batch in company.get("history", []):
            bid = batch.get("id")
            if not bid:
                continue
            add("calendar:" + cid + ":" + bid, f'{company.get("name", cid)} · {batch.get("cohort", "")} {batch.get("batch", "")}',
                ["calendar"], OP + "calendar-" + bid, rowvals(batch, FIELDS["calendar"]), ["calendar-" + bid])
        if company.get("prepare_mmdd"):
            add("calendar-prep:" + cid, company.get("name", cid) + " · 建议准备时间", ["calendar"],
                OP + "calendar-" + cid, {"建议关注日期": norm(company["prepare_mmdd"])}, ["calendar-" + cid])
    counselor = data.get("career_counselor_jobs", {})
    for row in counselor.get("jobs", []):
        rid = row.get("id")
        if rid:
            add("counselor:" + rid, f'{row.get("employer", "")} · {row.get("position", "")}',
                ["counselor"], PL + "counselor-" + rid, rowvals(row, FIELDS["counselor"]), ["counselor-" + rid])
    for row in counselor.get("target_institutions", []):
        name = row.get("name")
        if name:
            add("school:" + name, name + " · 高校跟踪", ["counselor"], FALLBACK["counselor"], rowvals(row, FIELDS["school"]))
    for row in data.get("career_interview", {}).get("items", []):
        rid = row.get("id")
        if rid:
            add("interview:" + rid, f'{row.get("employer", "")} · {row.get("topic", "")}', ["prepare"],
                PL + "interview-" + rid, rowvals(row, FIELDS["interview"]), ["interview-" + rid])
    for row in plans.get("records", []):
        rid = row.get("id")
        if rid:
            add("plan:" + rid, f'{row.get("name", "")} · {row.get("kind", "")}', ["archive"], OP + "plan-" + rid,
                rowvals(row, FIELDS["plan"]), ["plan-" + rid])
    config = data.get("career_job_sources", {})
    for row in config.get("postdoc_sources", []):
        rid = row.get("id")
        if rid:
            add("postdoc:" + rid, row.get("name", rid), ["archive"], OP + "source-" + rid,
                rowvals(row, FIELDS["postdoc"]), ["source-" + rid])
    weekly = plans.get("weekly_review", {})
    if weekly:
        add("weekly:latest", "周度深度调研 · " + str(weekly.get("reviewed_on", "")), ["archive"],
            OP + "career-weekly-review", rowvals(weekly, {"调研结论": "summary", "新线索": "new_leads",
                "复评结果": "reclassified", "待核事项": "unresolved"}), ["career-weekly-review"])
    policy = config.get("selection_standard", {})
    if policy:
        add("rules:standard", "职业筛选标准", ["rules"], FALLBACK["rules"],
            {"筛选规则": norm({k: v for k, v in policy.items() if k not in ("version", "approved_on")})}, ["career-selection-standard"])
    if counselor.get("selection_rules"):
        add("rules:counselor", "高校方向筛选规则", ["counselor"], FALLBACK["counselor"], {"筛选规则": norm(counselor["selection_rules"])})
    for row in data.get("career_alumni_watch", {}).get("destinations", []):
        rid = row.get("id")
        if rid:
            add("alumni:" + rid, row.get("employer", rid) + " · 同方向就业去向", ["alumni"],
                PL + "alumni-" + rid,
                rowvals(row, {"就业单位": "employer city", "培养来源": "group_id training year",
                    "历史去向": "kind role status fit", "来源": "source_url corroboration_url"}),
                ["alumni-" + rid])
    if "tracking" in data:
        # Never copy the notes into the feed; only detect a change in the published file.
        digest = hashlib.sha256(norm(data["tracking"]).encode()).hexdigest()
        add("tracking:notes", "岗位跟进记录", ["tracking"], FALLBACK["tracking"], {"跟进内容": digest}, ["career-tracking-notes"])
    for row in data.get("career_notifications", {}).get("events", []):
        if row.get("kind") != "deadline" or row.get("recommendation") is not True or not row.get("id"):
            continue
        rid = row["id"]
        add("deadline:" + rid, row.get("title", "报名即将截止"), ["notices"], NT + "notification-" + rid,
            {"报名提醒": norm(row.get("detail", ""))}, ["notification-" + rid])
    return result

def plain_value(value):
    if not isinstance(value, dict):
        return short(value, 100)
    return short(" / ".join(str(v) for v in value.values()), 100) or "待核实"

def diff(before, after, sha, stamp):
    events = []
    for key in sorted(before.keys() | after.keys()):
        old, new = before.get(key), after.get(key)
        if new and old and new["values"] == old["values"]:
            continue
        if old is None:
            kind, detail = "new", "新增网站收录记录；不代表已核验在招。"
            if key.startswith("deadline:"):
                kind, detail = "deadline", new["values"].get("报名提醒", "公告截止日期请查看详情。")
            elif key.startswith("calendar:"):
                detail = "新增招聘时间记录；历史批次不代表当前在招。"
            elif "jobs" not in new["modules"] and "counselor" not in new["modules"]:
                detail = "新增网站记录。"
        elif new is None:
            if key.startswith("deadline:"):
                continue
            kind, detail = "removed", "从当前网站清单移除；不推定招聘取消。"
        else:
            kind = "change"
            labels = [k for k in sorted(old["values"].keys() | new["values"].keys())
                      if old["values"].get(k) != new["values"].get(k)]
            concise = []
            for label in labels:
                if label.removeprefix("公告") in VALUE_LABELS:
                    concise.append(label + "：" + plain_value(old["values"].get(label, {})) + " → " + plain_value(new["values"].get(label, {})))
            detail = "变更：" + "、".join(labels) + ("；" + "；".join(concise[:2]) if concise else "")
        row = new or old
        event_id = hashlib.sha256((sha + "|" + key).encode()).hexdigest()[:24]
        events.append({"id": event_id, "key": key, "at": stamp, "kind": kind, "title": row["title"],
                       "detail": short(detail, 300), "modules": row["modules"], "url": row["url"], "aliases": row["aliases"]})
    return events

def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args], encoding="utf-8", stderr=subprocess.PIPE)

def load_revision(repo, revision, cache=None):
    # Cache by immutable Git blob, so each unchanged data file is decoded only once even
    # when automated searches generate many commits over the 30-day history.
    cache = {} if cache is None else cache
    listing = git(repo, "ls-tree", "-r", revision, "--", *FILES.values()).splitlines()
    objects = {}
    for line in listing:
        spec, path = line.split("\t", 1)
        _, kind, oid = spec.split()
        if kind == "blob":
            objects[path] = oid
    data = {}
    for name, path in FILES.items():
        oid = objects.get(path)
        if not oid:
            continue
        key = (name, oid)
        if key not in cache:
            raw = git(repo, "cat-file", "blob", oid)
            cache[key] = raw if name == "tracking" else json.loads(raw)
        data[name] = cache[key]
    return data

def build(repo, now=None, days=30):
    now = now or datetime.now(timezone.utc)
    cutoff = (now - timedelta(days=days)).isoformat()
    commits = git(repo, "log", "--first-parent", "--full-history", "--format=%H%x09%cI", "--since=" + cutoff,
                  "HEAD", "--", *FILES.values()).splitlines()
    truncated = git(repo, "rev-parse", "--is-shallow-repository").strip() == "true"
    commits = list(reversed(commits))
    cache = {}
    history = []
    if commits:
        first = commits[0].split("\t")[0]
        parent = subprocess.run(["git", "-C", str(repo), "rev-parse", first + "^"], capture_output=True, text=True)
        # Initial repo creation is treated as a baseline, not hundreds of newly advertised roles.
        previous = rows(load_revision(repo, parent.stdout.strip(), cache)) if parent.returncode == 0 else None
        for line in commits:
            sha, stamp = line.split("\t", 1)
            current = rows(load_revision(repo, sha, cache))
            if previous is not None:
                history.extend(diff(previous, current, sha, stamp))
            previous = current
    current = rows(load_revision(repo, "HEAD", cache))
    # Historical entries always jump to the current record if it still exists (or its module if removed).
    for event in history:
        active = current.get(event["key"])
        if active:
            event["url"], event["aliases"] = active["url"], active["aliases"]
        else:
            event["url"], event["aliases"] = FALLBACK[event["modules"][0]], []
    history.sort(key=lambda x: (datetime.fromisoformat(x["at"]), x["id"]), reverse=True)
    return {"schema": 1, "status": "partial" if truncated else "ok", "days": days, "events": history}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--output", type=Path, default=Path("_site/assets/data/career-update-feed.json"))
    a = p.parse_args()
    result = build(a.repo)
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("Career changes:", len(result["events"]), "events,", result["status"])

if __name__ == "__main__":
    main()
