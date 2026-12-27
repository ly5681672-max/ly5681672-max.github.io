#!/usr/bin/env python3
"""Merge the weekly (ChatGPT / Doubao) career research queue into durable evidence assets.

See docs/CAREER_INGEST_RULES.md for the file contracts:
  * _data/career_target_units.json      -> units (企业库)
  * _data/career_recruitment_plans.json -> position_evidence (岗位证据库) + weekly_review (周度摘要)
  * _data/career_job_updates.json       -> 每日自动化生成的在招结果，周更禁止直接写入

Usage: python3 scripts/career_weekly_ingest.py [--dry-run|--apply] [--force]
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "_data" / "career_weekly_ingest_queue.json"
PLANS = ROOT / "_data" / "career_recruitment_plans.json"
UNITS = ROOT / "_data" / "career_target_units.json"
HISTORY_CAP = 52
REQUIRED = ("id", "unit", "unit_id", "position", "location", "degree", "source_url", "reviewed_on")
URL_FIELDS = ("source_url", "monitor_url", "salary_source", "education_source", "official_notice_url")
TRACKS = {"investigate", "backup", "low", "pending_scope", "parttime"}
# The page only renders these employer groups; any other value hides the evidence row.
GROUPS = {"soe", "foreign", "listed", "research", "postdoc", "parttime"}
HTTPS = re.compile(r"^https://[^\s]+$")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, data):
    Path(path).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def norm(value):
    return re.sub(r"\s+", "", str(value or "")).casefold()


def short_name(name):
    return re.split(r"[（(]", str(name or ""))[0].strip()


def unit_index(units):
    by_id, by_name = {}, {}
    for unit in units.get("units", []):
        by_id[unit["id"]] = unit
        for key in {norm(unit.get("name")), norm(short_name(unit.get("name")))}:
            if key:
                by_name.setdefault(key, []).append(unit["id"])
    return by_id, by_name


def resolve_unit_id(row, by_id, by_name):
    explicit = str(row.get("unit_id") or "").strip()
    if explicit:
        if explicit not in by_id:
            raise ValueError(f"未知 unit_id: {explicit}")
        return explicit
    for key in {norm(row.get("unit")), norm(short_name(row.get("unit")))}:
        hits = by_name.get(key, [])
        if len(hits) == 1:
            return hits[0]
        if len(hits) > 1:
            raise ValueError(f"单位名匹配到多个 unit_id: {row.get('unit')} -> {hits}")
    raise ValueError(f"无法绑定唯一 unit_id: {row.get('unit')}")


def validate(row, seen_ids):
    errors = []
    for field in REQUIRED:
        if not str(row.get(field) or "").strip():
            errors.append(f"缺字段 {field}")
    for field in URL_FIELDS:
        value = row.get(field)
        if value and not HTTPS.match(str(value)):
            errors.append(f"{field} 必须是 https 绝对链接")
    reviewed = str(row.get("reviewed_on") or "")
    if reviewed and not re.match(r"^\d{4}-\d{2}-\d{2}$", reviewed):
        errors.append("reviewed_on 必须是 YYYY-MM-DD")
    if row.get("professional_fit_verified") is True:
        for field in ("fit_evidence_quote", "notice_title", "personal_advantage"):
            if not str(row.get(field) or "").strip():
                errors.append(f"professional_fit_verified=true 需要 {field}")
        if row.get("review_track") != "investigate":
            errors.append("professional_fit_verified=true 仅允许 review_track=investigate")
    if row.get("review_track") not in TRACKS:
        errors.append(f"review_track 取值不合法: {row.get('review_track')}")
    if row.get("group") not in GROUPS:
        errors.append(f"group 必须在页面可渲染分组内({sorted(GROUPS)}): {row.get('group')}")
    if row.get("id") in seen_ids:
        errors.append(f"id 已存在: {row.get('id')}（更新请用 position_evidence_update）")
    return errors


def merge(plans, queue, units):
    by_id, by_name = unit_index(units)
    evidence = plans.setdefault("position_evidence", [])
    excluded = plans.get("excluded_position_evidence", [])
    seen_ids = {r["id"] for r in evidence} | {r["id"] for r in excluded if r.get("id")}
    seen_pairs = {(norm(r.get("source_url")), norm(r.get("position"))) for r in evidence}
    result = {"added": [], "updated": [], "linked": [], "errors": []}

    for row in queue.get("position_evidence") or []:
        row = dict(row)
        try:
            row["unit_id"] = resolve_unit_id(row, by_id, by_name)
        except ValueError as exc:
            result["errors"].append({"id": row.get("id"), "errors": [str(exc)]})
            continue
        errors = validate(row, seen_ids)
        pair = (norm(row.get("source_url")), norm(row.get("position")))
        if not errors and pair in seen_pairs:
            errors = ["同一公告来源 + 岗位名已存在"]
        if errors:
            result["errors"].append({"id": row.get("id"), "errors": errors})
            continue
        row.setdefault("status", "公告原文已记录；报名状态待每日监测复核")
        row.setdefault("eligibility", "个人资格待本人复核")
        row.setdefault("consolidated_standard", "D-待核实")
        row["ingested_by"] = "weekly-ingest"
        evidence.append(row)
        seen_ids.add(row["id"])
        seen_pairs.add(pair)
        result["added"].append(row["id"])

    for patch in queue.get("position_evidence_update") or []:
        target_id = patch.get("id")
        current = next((r for r in evidence if r["id"] == target_id), None)
        if current is None:
            result["errors"].append({"id": target_id, "errors": ["更新目标不存在"]})
            continue
        if patch.get("group") and patch["group"] not in GROUPS:
            result["errors"].append({"id": target_id, "errors": [f"group 不可渲染: {patch['group']}"]})
            continue
        for field in URL_FIELDS:
            if patch.get(field) and not HTTPS.match(str(patch[field])):
                result["errors"].append({"id": target_id, "errors": [f"{field} 必须是 https 绝对链接"]})
        if patch.get("unit_id"):
            try:
                patch = dict(patch, unit_id=resolve_unit_id(patch, by_id, by_name))
            except ValueError as exc:
                result["errors"].append({"id": target_id, "errors": [str(exc)]})
                continue
        for key, value in patch.items():
            if key != "id" and current.get(key) != value:
                current[key] = value
        current["ingested_by"] = "weekly-ingest"
        result["updated"].append(target_id)

    if queue.get("backfill_unit_id", True):
        for row in evidence:
            if row.get("unit_id"):
                continue
            try:
                row["unit_id"] = resolve_unit_id(row, by_id, by_name)
                result["linked"].append(row["id"])
            except ValueError:
                continue
    return result


def rotate(plans, weekly):
    if not weekly:
        return False
    current = plans.get("weekly_review") or {}
    fields = ("reviewed_on", "summary", "new_leads", "reclassified", "unresolved")
    if all(current.get(f) == weekly.get(f) for f in fields):
        return False
    if current.get("reviewed_on"):
        history = plans.setdefault("weekly_review_history", [])
        if not any(h.get("reviewed_on") == current["reviewed_on"] for h in history):
            history.append({f: current.get(f, "") for f in fields})
            del history[:-HISTORY_CAP]
    plans["weekly_review"] = {f: str(weekly.get(f) or "") for f in fields}
    return True


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--force", action="store_true", help="同周同版本重复应用（调试用）")
    args = parser.parse_args(argv)
    if args.dry_run == args.apply:
        parser.error("choose exactly one of --dry-run or --apply")
    if not QUEUE.exists():
        print("[ingest] 无调研队列文件，跳过")
        return 0

    queue, plans, units = load(QUEUE), load(PLANS), load(UNITS)
    week = str(queue.get("week_of") or "")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", week):
        raise SystemExit("[ingest] week_of 必须是 YYYY-MM-DD")
    revision = int(queue.get("revision") or 1)
    log = plans.setdefault("ingest_log", [])
    done = any(e.get("week_of") == week and int(e.get("revision") or 1) == revision for e in log)
    if done and not args.force:
        print(f"[ingest] {week} revision {revision} 已入库，跳过（幂等）")
        return 0

    result = merge(plans, queue, units)
    rotated = rotate(plans, queue.get("weekly_review"))
    if result["errors"]:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        raise SystemExit("[ingest] 队列校验失败，未写入")

    stamp = datetime.now(timezone(timedelta(hours=8)))
    log.append({
        "week_of": week,
        "revision": revision,
        "applied_at": stamp.isoformat(timespec="seconds"),
        "source": queue.get("source") or "doubao-weekly-research",
        "added": result["added"],
        "updated": result["updated"],
        "linked_unit_ids": len(result["linked"]),
        "weekly_review": rotated,
    })
    print(json.dumps({"week_of": week, "revision": revision, **result, "weekly_review_rotated": rotated},
                     ensure_ascii=False, indent=2))
    if args.apply:
        save(PLANS, plans)
        print(f"[ingest] 已写入 career_recruitment_plans.json: evidence={len(plans['position_evidence'])} "
              f"history={len(plans.get('weekly_review_history', []))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
