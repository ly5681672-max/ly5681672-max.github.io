#!/usr/bin/env python3
"""Recheck curated notices and reconcile (not append) the derived active feed.

Each evidence row persists separately. Only the original official gate may
confirm an active notice; failure removes its stale derived active record.
No paid provider is called.
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve()
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent))
import update_career_jobs as ucj
from career_weekly_ingest import canonical_url, norm, save

PLANS = ROOT / "_data" / "career_recruitment_plans.json"
UNITS = ROOT / "_data" / "career_target_units.json"
SOURCES = ROOT / "_data" / "career_job_sources.json"
FEED = ROOT / "_data" / "career_job_updates.json"

CLOSED_TERMS = (
    "报名已截止", "报名已结束", "招聘已结束", "招聘已截止", "停止报名", "取消招聘",
    "报名通道已关闭", "招聘公告作废", "拟录用公示", "录用结果公示", "职位已下线", "招聘已过期",
)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def role_id(job):
    return job.get("matched_role_id") or job.get("evidence_row_id") or ""


def notice_url(row):
    return row.get("official_notice_url") or row.get("source_url") or ""


def matches_evidence(job, row):
    rid = row["id"]
    if job.get("id") == "ev-" + rid or role_id(job) == rid:
        return True
    # A shared announcement may contain many positions. Do not remove another role.
    if role_id(job):
        return False
    url = canonical_url(notice_url(row))
    if not url or canonical_url(job.get("official_notice_url")) != url:
        return False
    title = norm(job.get("matched_position") or job.get("position") or job.get("title"))
    return bool(title and title == norm(row.get("position")))


def job_key(job):
    rid = role_id(job)
    if rid:
        return ("role", rid)
    url = canonical_url(job.get("official_notice_url"))
    title = norm(job.get("matched_position") or job.get("position") or job.get("title"))
    if url and title:
        return ("notice-position", url, title, job.get("application_start"), job.get("application_deadline"))
    return ("id", job.get("id"))


def reconcile(feed, rows, checks, promoted, config):
    # Remove every old job belonging to a now-rechecked role (including search
    # and paid discovery IDs); only verified replacements can be reinserted.
    managed = [row for row in rows if row["id"] in checks]
    retained = [
        job for job in feed.get("jobs", [])
        if not any(matches_evidence(job, row) for row in managed)
        and not (str(job.get("id", "")).startswith("ev-") and job["id"][3:] not in {row["id"] for row in rows})
    ]
    by_key = {}
    # Prefer freshly revalidated curated records over concurrent discovery results.
    for job in retained + promoted:
        key = job_key(job)
        old = by_key.get(key)
        if old is None or job.get("evidence_row_id") or (
            not old.get("evidence_row_id") and str(job.get("verified_at", "")) >= str(old.get("verified_at", ""))
        ):
            by_key[key] = job
    jobs = sorted(by_key.values(), key=lambda row: (
        row.get("campus_priority", False), row.get("research_priority", 1),
        row.get("publication_date", ""), row.get("match_score", 0),
    ), reverse=True)
    feed["jobs"] = jobs
    feed["evidence_notice_checks"] = checks
    feed["group_counts"] = {
        group["id"]: sum(row.get("employer_group") == group["id"] for row in jobs)
        for group in config.get("employer_groups", [])
    }
    feed["postdoc_count"] = sum(row.get("display_group") == "postdoc" for row in jobs)
    return feed


def recheck(plans, units, feed, config, now, limit=0):
    config = dict(config, reviewed_position_evidence=plans.get("position_evidence", []))
    unit_ids = {unit["id"] for unit in units.get("units", [])}
    all_rows = plans.get("position_evidence", [])
    rows = all_rows[:limit] if limit else all_rows
    today = now.astimezone(timezone(timedelta(hours=8))).date().isoformat()
    checks, promoted = {}, []
    for row in rows:
        url = notice_url(row)
        host = urlparse(url).hostname or ""
        record = {
            "id": "ev-" + row["id"],
            "title": row.get("notice_title") or row.get("position") or row["id"],
            "official_notice_url": url,
            "publisher_domain": host,
            "publication_date": row.get("publication_date", ""),
            "summary": row.get("demand", ""),
        }
        verdict, reason, verified, gate = "UNKNOWN", "", None, "not_evaluated"
        if canonical_url(url):
            try:
                _, heading, body = ucj.fetch_official_notice(url, {"official_domains": [host]})
                norm_body = ucj.re.sub(r"\s+", "", (heading + " " + body)).casefold()
                if any(term in norm_body for term in CLOSED_TERMS):
                    verdict, reason = "CLOSED_MARKER", "closed_or_cancelled"
                else:
                    verdict = "READABLE"
            except Exception as exc:
                verdict, reason = "UNREADABLE", type(exc).__name__
        else:
            verdict, reason = "UNREADABLE", "source_url_invalid"

        job_id = ""
        if verdict == "READABLE":
            try:
                verified, reason = ucj.verify_active_notice(record, config, now)
            except Exception as exc:
                verified, reason = None, type(exc).__name__
            gate = reason
            if verified:
                gate = "announced_open"
                # Announcement validity alone is not a professionally matched role.
                if (verified.get("professional_fit_verified") is True
                        and verified.get("matched_role_id") == row["id"]
                        and verified.get("recruitment_status") == "ANNOUNCED_OPEN"):
                    job_id = "ev-" + row["id"]
                    job = dict(verified)
                    job.update(
                        id=job_id, evidence_row_id=row["id"],
                        employer_name=verified.get("employer_name") or row.get("unit", ""),
                        unit_id=row.get("unit_id", "") if row.get("unit_id") in unit_ids else "",
                        fit_summary=row.get("fit_summary", ""), review_track=row.get("review_track", ""),
                        source_kind="岗位证据库 · 每日官方公告复核",
                    )
                    promoted.append(job)
                else:
                    reason = "professional_fit_unverified"

        checks[row["id"]] = {
            "verdict": verdict, "gate": gate, "reason": reason,
            "checked_on": today, "checked_at": now.isoformat(timespec="seconds"),
            "url": url, "promoted_job_id": job_id,
        }

    summary = {
        "checked": len(rows),
        "readable": sum(c["verdict"] == "READABLE" for c in checks.values()),
        "gate_announced_open": sum(c["gate"] == "announced_open" for c in checks.values()),
        "unreadable": sum(c["verdict"] == "UNREADABLE" for c in checks.values()),
        "closed_marker": sum(c["verdict"] == "CLOSED_MARKER" for c in checks.values()),
        "promoted": [job["id"] for job in promoted],
    }
    return reconcile(feed, all_rows, checks, promoted, config), summary


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--limit", type=int, default=0, help="仅 dry-run 可限制复核条数")
    args = parser.parse_args(argv)
    if args.dry_run == args.apply or args.limit < 0 or (args.apply and args.limit):
        parser.error("choose --dry-run or --apply; --limit is dry-run only")
    data, summary = recheck(read(PLANS), read(UNITS), read(FEED), read(SOURCES), datetime.now(timezone.utc), args.limit)
    print(json.dumps({"evidence_notice_recheck": summary}, ensure_ascii=False, indent=2))
    if args.apply:
        save(FEED, data)
        print(f"[recheck] jobs={len(data['jobs'])}; 通过复核 {len(summary['promoted'])}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
