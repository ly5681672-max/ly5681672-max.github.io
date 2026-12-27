#!/usr/bin/env python3
"""Actively re-check every curated 岗位证据 source URL on each daily run.

Rationale: search-engine discovery may never re-surface a curated notice, so the daily
monitor would otherwise stop seeing it. This script fetches `position_evidence[*].source_url`
directly, re-uses the *same* active-notice gate as the daily discovery pipeline
(`update_career_jobs.verify_active_notice`, fail-closed), and:

* records a page-level verdict per evidence row (READABLE / UNREADABLE / CLOSED_MARKER),
* records the strict gate result separately (`gate`: announced_open or a fail reason),
* only when the strict gate passes does it append an `ANNOUNCED_OPEN` job to
  `_data/career_job_updates.json` (never inventing a status by itself).

Run after `scripts/update_career_jobs.py --apply`, before the workflow commits the feed.
Usage: python3 scripts/career_evidence_recheck.py [--dry-run|--apply] [--limit N]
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
import update_career_jobs as ucj  # noqa: E402

PLANS = ROOT / "_data" / "career_recruitment_plans.json"
UNITS = ROOT / "_data" / "career_target_units.json"
SOURCES = ROOT / "_data" / "career_job_sources.json"
FEED = ROOT / "_data" / "career_job_updates.json"

CLOSED_TERMS = (
    "报名已截止", "报名已结束", "招聘已结束", "招聘已截止", "停止报名", "取消招聘",
    "报名通道已关闭", "招聘公告作废", "拟录用公示", "录用结果公示", "职位已下线", "招聘已过期",
)


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--limit", type=int, default=0, help="最多复核多少条（0 为全部）")
    args = parser.parse_args(argv)
    if args.dry_run == args.apply:
        parser.error("choose exactly one of --dry-run or --apply")

    plans, units, feed = read(PLANS), read(UNITS), read(FEED)
    config = read(SOURCES)
    config["reviewed_position_evidence"] = plans.get("position_evidence", [])
    unit_ids = {unit["id"] for unit in units.get("units", [])}
    now = datetime.now(timezone.utc)
    today = now.astimezone(timezone(timedelta(hours=8))).date().isoformat()

    rows = [row for row in plans.get("position_evidence", []) if str(row.get("source_url", "")).startswith("https://")]
    if args.limit:
        rows = rows[: args.limit]

    checks, promoted = {}, []
    existing_ids = {str(job.get("id")) for job in feed.get("jobs", [])}
    for row in rows:
        url = row["source_url"]
        host = urlparse(url).hostname or ""
        record = {
            "id": "ev-" + row["id"],
            "title": row.get("notice_title") or row.get("position") or row["id"],
            "official_notice_url": url,
            "publisher_domain": host,
            "publication_date": row.get("reviewed_on", ""),
            "summary": row.get("demand", ""),
        }
        verdict, reason, verified, gate = "UNKNOWN", "", None, ""
        try:
            _, heading, body = ucj.fetch_official_notice(url, {"official_domains": [host]})
            norm_body = ucj.re.sub(r"\s+", "", (heading + " " + body)).casefold()
            if any(term in norm_body for term in CLOSED_TERMS):
                verdict, reason = "CLOSED_MARKER", "closed_or_cancelled"
            else:
                verdict = "READABLE"
        except Exception as exc:  # fail closed, keep the evidence row untouched
            verdict, reason = "UNREADABLE", type(exc).__name__

        if verdict == "READABLE":
            try:
                verified, reason = ucj.verify_active_notice(record, config, now)
            except Exception as exc:
                verified, reason = None, type(exc).__name__
            gate = reason
            if verified:
                gate = "announced_open"
                job = dict(verified)
                job.update(
                    id="ev-" + row["id"],
                    evidence_row_id=row["id"],
                    employer_name=verified.get("employer_name") or row.get("unit", ""),
                    unit_id=row.get("unit_id", "") if row.get("unit_id") in unit_ids else "",
                    fit_summary=row.get("fit_summary", ""),
                    review_track=row.get("review_track", ""),
                    source_kind="岗位证据库 · 每日官方公告复核",
                )
                job.setdefault("matched_position", job.get("title", ""))
                if job["id"] not in existing_ids:
                    promoted.append(job)
                    existing_ids.add(job["id"])

        checks[row["id"]] = {
            "verdict": verdict,
            "gate": gate or "not_evaluated",
            "reason": reason,
            "checked_on": today,
            "checked_at": now.isoformat(timespec="seconds"),
            "url": url,
            "promoted_job_id": ("ev-" + row["id"]) if any(j["id"] == "ev-" + row["id"] for j in promoted) else "",
        }

    summary = {
        "checked": len(rows),
        "readable": sum(1 for c in checks.values() if c["verdict"] == "READABLE"),
        "gate_announced_open": sum(1 for c in checks.values() if c["gate"] == "announced_open"),
        "unreadable": sum(1 for c in checks.values() if c["verdict"] == "UNREADABLE"),
        "closed_marker": sum(1 for c in checks.values() if c["verdict"] == "CLOSED_MARKER"),
        "promoted": [job["id"] for job in promoted],
    }
    print(json.dumps({"evidence_notice_recheck": summary}, ensure_ascii=False, indent=2))
    if args.apply:
        feed["evidence_notice_checks"] = checks
        feed["jobs"] = feed.get("jobs", []) + promoted
        FEED.write_text(json.dumps(feed, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[recheck] 写入 {FEED.relative_to(ROOT)}：jobs={len(feed['jobs'])}，新增 {len(promoted)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
