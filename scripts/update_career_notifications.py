#!/usr/bin/env python3
"""Generate site-only recruitment events from the existing daily feed and curated data.
No new search, external messaging, account or subscription service is used.
"""
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data"
OUTPUT = DATA / "career_notifications.json"
GROUPS = {"soe": "career-soe", "foreign": "career-foreign", "listed": "career-listed", "research": "career-research", "postdoc": "career-postdoc", "parttime": "career-parttime"}
FIELDS = {
  "role": [
    "professional_fit_verified", "fit_evidence_quote",
    "position",
    "unit",
    "status",
    "degree",
    "location",
    "demand",
    "salary",
    "growth",
    "grade",
    "scope_verdict",
    "personal_advantage",
    "next_question",
    "source_url",
    "ai_catalysis_focus",
    "ai_fit",
    "review_track", "review_class", "technical_basis", "deliverable", "compensation_check", "application_route", "eligibility", "education_requirement", "gap", "method_fit", "reaction_fit", "technical_source"
  ],
  "plan": [
    "name",
    "kind",
    "status",
    "cycle",
    "scope",
    "roles",
    "fit",
    "evidence_url"
  ],
  "institute": [
    "name",
    "institute_type",
    "ownership",
    "location",
    "watch_roles",
    "fit",
    "evidence_note",
    "status",
    "sources"
  ],
  "postdoc": [
    "name",
    "status",
    "direction",
    "location",
    "monitor_url"
  ],
  "policy": ["version", "sections", "professional_fit_gate"],
  "weekly": ["reviewed_on", "summary", "new_leads", "reclassified", "unresolved"],
  "active": [
    "professional_fit_verified", "matched_position", "fit_evidence_quote", "personal_advantage",
    "title",
    "application_start",
    "application_deadline",
    "location",
    "employer_name",
    "official_notice_url",
    "research_priority"
  ]
}
LABELS = {"active": "报名期内公告", "role": "岗位线索", "plan": "招聘计划", "institute": "央国企目标单位", "postdoc": "博士后渠道", "policy": "筛选标准", "weekly": "周度深度调研"}


def make_snapshot(feed, plans, units, config):
    rows = {}

    def add(kind, row, title, anchor, fallback, source_state=""):
        rows[kind + ":" + row["id"]] = {
            "kind": kind, "title": title, "anchor": anchor, "fallback": fallback, "recommendation": True,
            "values": [row.get(field) for field in FIELDS[kind]],
            "source_state": source_state,
            "deadline": row.get("application_deadline", "") if kind == "active" else "",
        }

    policy = config.get("selection_standard")
    if policy:
        add("policy", dict(policy, id="approved"), policy["title"], "career-policy", "career-policy")
    weekly = plans.get("weekly_review")
    if weekly and all(weekly.get(field) for field in FIELDS["weekly"]):
        add("weekly", dict(weekly, id="latest"), "周度深度调研 · " + weekly["reviewed_on"], "career-weekly-review", "career-weekly-review")

    for row in plans.get("position_evidence", []):
        if (row.get("professional_fit_verified") is True and row.get("review_track") == "investigate"
                and row.get("fit_evidence_quote") and row.get("personal_advantage") and row.get("source_url")):
            add("role", row, row["unit"] + " · " + row["position"], "position-" + row["id"], GROUPS.get(row["group"], "career-match"),
                feed.get("position_evidence_checks", {}).get(row["id"], {}).get("state", ""))
    for row in feed.get("jobs", []):
        if (row.get("recruitment_status") == "ANNOUNCED_OPEN" and row.get("professional_fit_verified") is True
                and row.get("fit_evidence_quote") and row.get("personal_advantage")
                and "role:" + str(row.get("matched_role_id")) in rows):
            group = "postdoc" if row.get("display_group") == "postdoc" else row.get("employer_group")
            add("active", row, row.get("matched_position", row["title"]), "job-" + row["id"], GROUPS.get(group, "career-match"))
    return rows


def update(previous, current, now):
    """Compare meaningful fields only; never infer a new vacancy from a source hash."""
    stamp = now.astimezone(timezone.utc).isoformat(timespec="seconds")
    today = now.astimezone(timezone(timedelta(hours=8))).date()
    old = previous["snapshot"]
    events = list(previous["events"])
    seen = {event["id"] for event in events}

    def emit(key, row, kind, label, detail, identity=None):
        event_id = hashlib.sha256((identity or "|".join((key, kind, stamp, detail))).encode()).hexdigest()[:24]
        if event_id not in seen:
            events.append({"id": event_id, "key": key, "kind": kind, "label": label,
                           "title": row["title"], "detail": detail, "at": stamp, "fallback": row["fallback"], "recommendation": True})
            seen.add(event_id)

    for key, row in current.items():
        before = old.get(key)
        label = LABELS[row["kind"]]
        if before is None:
            if row["kind"] == "policy":
                emit(key, row, "new", "最高筛选标准已确认", "网站、每日监测及周度深度调研使用已确认七项标准；不属于招聘新增。")
            elif row["kind"] == "weekly":
                emit(key, row, "new", "周度深度调研已记录", "查看实际完成的新增机会、复评结果和未核实事项；不代表所有岗位均在招。")
            elif row["kind"] == "active":
                emit(key, row, "new", "新增报名期内公告", "具体科研岗位与个人优势已核验，官方公告通过报名期核验；个人资格及系统受理仍须确认。")
            else:
                emit(key, row, "new", "新增" + label, "新增网站收录记录，非已核验在招岗位。")
        elif before["values"] != row["values"] or before["kind"] != row["kind"]:
            emit(key, row, "change", label + "更新", "具体内容、评估依据或状态已更新；请查看当前详情，不代表新增招聘。")
        if before and before.get("source_state") and row.get("source_state") and before["source_state"] != row["source_state"]:
            emit(key, row, "source", "来源核查变化", "来源核查状态：" + before["source_state"] + " → " + row["source_state"] + "；不等同岗位状态变化。")
        if row["kind"] == "active" and row.get("deadline"):
            try:
                days = (date.fromisoformat(row["deadline"]) - today).days
            except ValueError:
                continue
            if 0 < days <= 3:
                emit(key, row, "deadline", "报名即将截止", "公告截止日期：" + row["deadline"] + "（北京时间）；请以招聘方实际截止时刻为准。",
                     identity="deadline|" + key + "|" + row["deadline"])
    for key, row in old.items():
        if key not in current:
            if row["kind"] == "active":
                emit(key, row, "removed", "不再列入报名期内公告", "本次未通过现有在招展示条件；可能到期、失去核验依据或不再符合筛选条件，不推定招聘取消。")
            else:
                emit(key, row, "removed", label_for_removal(row), "已退出当前清单；以现行筛选和详情为准。")
    events.sort(key=lambda event: (event["at"], event["id"]), reverse=True)
    return {"schema": 1, "updated_at": stamp, "baseline_at": previous["baseline_at"],
            "snapshot": current, "events": events}


def label_for_removal(row):
    return LABELS[row["kind"]] + "退出当前清单"


def read(name):
    return json.loads((DATA / (name + ".json")).read_text(encoding="utf-8"))


def main():
    previous = read("career_notifications")
    feed = read("career_job_updates")
    # Preserve the historical event archive, but do not emit migration removals for legacy channel rows.
    previous["snapshot"] = {key: row for key, row in previous["snapshot"].items()
                            if row.get("recommendation") is True or row.get("kind") in ("policy", "weekly")}
    current = make_snapshot(feed, read("career_recruitment_plans"), read("career_target_units"), read("career_job_sources"))
    now = datetime.now(timezone.utc)
    result = update(previous, current, now)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Career notifications:", len(result["events"]), "historical events;", len(current), "current records")


if __name__ == "__main__":
    main()
