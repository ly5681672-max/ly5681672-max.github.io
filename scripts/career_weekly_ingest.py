#!/usr/bin/env python3
"""Merge the weekly (ChatGPT/Doubao) career research queue into the durable evidence assets.

Unified ingestion rule (see docs/CAREER_INGEST_RULES.md):

* `_data/career_target_units.json`     -> 意向企业库（单位级，长期）
* `_data/career_recruitment_plans.json` -> `position_evidence`（岗位证据，长期）
                                         -> `weekly_review`（本周调研摘要，保留历史）
* `_data/career_job_updates.json`       -> 每日自动化生成的在招结果（禁止周更直接写入）

The weekly queue is written to `_data/career_weekly_ingest_queue.json`. This script
validates it (https sources, unique id, unit binding, verified-fit gate), appends or
updates `position_evidence`, rotates `weekly_review` into `weekly_review_history`,
and records an audit entry in `ingest_log`. It is idempotent per `week_of` + `revision`.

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
# Only these groups are rendered by the career page; anything else would hide the evidence.
RENDERED_GROUPS = {"soe", "foreign", "listed", "research", "postdoc", "parttime"}
HTTPS = re.compile(r"^https://[^\s]+$")


def inline(value) -> str:
    return json.dumps(value, ensure_ascii=False)


def dump(value, level: int = 0, width: int = 0) -> str:
    """Prettier-like writer: short scalar arrays stay inline, objects go multi-line."""
    pad = "  " * level
    if isinstance(value, dict):
        if not value:
            return "{}"
        items = []
        for key, item in value.items():
            items.append(f'{pad}  {inline(str(key))}: {dump(item, level + 1, len(pad) + 2 + len(inline(str(key))) + 2)}')
        return "{\n" + ",\n".join(items) + "\n" + pad + "}"
    if isinstance(value, list):
        if not value:
            return "[]"
        flat = inline(value)
        if "\n" not in flat and all(not isinstance(v, (dict, list)) for v in value) and width + len(flat) <= 104:
            return flat
        rows = [f"{pad}  {dump(item, level + 1, len(pad) + 2)}" for item in value]
        return "[\n" + ",\n".join(rows) + "\n" + pad + "]"
    return inline(value)


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path: Path, data) -> str:
    text = dump(data) + "\n"
    path.write_text(text, encoding="utf-8")
    return text


def norm(value: str) -> str:
    return re.sub(r"\s+", "", str(value or "")).casefold()


def short_name(name: str) -> str:
    return re.split(r"[（(]", str(name or ""))[0].strip()


def unit_index(units: dict) -> tuple[dict, dict]:
    by_id, by_name = {}, {}
    for unit in units.get("units", []):
        by_id[unit["id"]] = unit
        for key in {norm(unit.get("name", "")), norm(short_name(unit.get("name", "")))}:
            if key:
                by_name.setdefault(key, []).append(unit["id"])
    return by_id, by_name


def resolve_unit_id(row: dict, by_id: dict, by_name: dict) -> str:
    explicit = str(row.get("unit_id") or "").strip()
    if explicit:
        if explicit not in by_id:
            raise SystemExit(f"[ingest] 未知 unit_id：{explicit}（{row.get('id')}）")
        return explicit
    for key in {norm(row.get("unit", "")), norm(short_name(row.get("unit", "")))}:
        matches = by_name.get(key, [])
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            raise SystemExit(f"[ingest] 单位名对应多个 unit_id，无法唯一绑定：{row.get('unit')} -> {matches}")
    raise SystemExit(f"[ingest] 无法把岗位证据绑定到唯一 unit_id：{row.get('unit')}（{row.get('id')}）")


def validate(row: dict, existing_ids: dict) -> list[str]:
    errors = []
    for field in REQUIRED:
        if not str(row.get(field) or "").strip():
            errors.append(f"缺字段 {field}")
    for field in ("source_url", "monitor_url", "salary_source", "growth_source", "education_source", "official_notice_url"):
        value = row.get(field)
        if value and not HTTPS.match(str(value)):
            errors.append(f"{field} 必须是 https 绝对链接")
    reviewed = str(row.get("reviewed_on") or "")
    if reviewed and not re.match(r"^\d{4}-\d{2}-\d{2}$", reviewed):
        errors.append("reviewed_on 必须是 YYYY-MM-DD")
    # Verified-fit gate mirrors the daily verifier: no quote, no claim of professional verification.
    if row.get("professional_fit_verified") is True:
        for field in ("fit_evidence_quote", "notice_title", "personal_advantage"):
            if not str(row.get(field) or "").strip():
                errors.append(f"professional_fit_verified=true 需要 {field}")
        if row.get("review_track") != "investigate":
            errors.append("professional_fit_verified=true 仅允许 review_track=investigate")
    if row.get("review_track") not in {"investigate", "backup", "low", "pending_scope", "parttime"}:
        errors.append(f"review_track 取值不合法：{row.get('review_track')}")
    if row.get("group") not in RENDERED_GROUPS:
        errors.append(f"group 必须是页面可渲染分组之一（{'、'.join(sorted(RENDERED_GROUPS))}），当前：{row.get('group')}")
    if row.get("id") in existing_ids:
        errors.append(f"id 已存在（{row.get('id')}），如需更新请放进 position_evidence_update")
    return errors


def merge_evidence(plans: dict, queue: dict, units: dict, force: bool) -> dict:
    by_id, by_name = unit_index(units)
    evidence = plans.setdefault("position_evidence", [])
    existing_ids = {row["id"] for row in evidence} | {row["id"] for row in plans.get("excluded_position_evidence", [])}
    existing_pairs = {(norm(row.get("source_url")), norm(row.get("position"))) for row in evidence}
    changes = {"added": [], "updated": [], "skipped_duplicate": [], "linked": [], "errors": []}

    for row in queue.get("position_evidence") or []:
        row = dict(row)
        row["unit_id"] = resolve_unit_id(row, by_id, by_name)
        errors = validate(row, existing_ids)
        # Duplicate by announcement + position is a duplicate even with a new id.
        if not errors and (norm(row.get("source_url")), norm(row.get("position"))) in existing_pairs:
            errors = ["同一公告来源+岗位名已存在"]
        if errors:
            changes["errors"].append({"id": row.get("id"), "errors": errors})
            continue
        row.setdefault("status", "公告原文已记录；报名状态待每日监测复核")
        row.setdefault("eligibility", "个人资格待本人复核")
        row.setdefault("consolidated_standard", "D-待核实")
        row["ingested_by"] = "weekly-ingest"
        evidence.append(row)
        existing_ids.add(row["id"])
        existing_pairs.add((norm(row.get("source_url")), norm(row.get("position")))
        changes["added"].append(row["id"])

    for patch in queue.get("position_evidence_update") or []:
        target_id = patch.get("id")
        current = next((row for row in evidence if row["id"] == target_id), None)
        if current is None:
            changes["errors"].append({"id": target_id, "errors": ["更新目标不存在"]})
            continue
        if patch.get("group") and patch["group"] not in RENDERED_GROUPS:
            changes["errors"].append({"id": target_id, "errors": [f"group 不可渲染：{patch['group']}"]})
            continue
        if patch.get("unit_id"):
            patch["unit_id"] = resolve_unit_id(patch, by_id, by_name)
        for field in ("source_url", "monitor_url", "official_notice_url"):
            if patch.get(field) and not HTTPS.match(str(patch[field])):
                changes["errors"].append({"id": target_id, "errors": [f"{field} 必须是 https 绝对链接"]})
        for key, value in patch.items():
            if key == "id":
                continue
            if current.get(key) != value:
                current[key] = value
        current["ingested_by"] = "weekly-ingest"
        changes["updated"].append(target_id)

    # Backfill unit_id on older rows when (and only when) the unit name resolves uniquely.
    changes["linked"] = 0
    if queue.get("backfill_unit_id", True):
        for row in evidence:
            if row.get("unit_id"):
                continue
            try:
                row["unit_id"] = resolve_unit_id(row, by_id, by_name)
                changes["linked"] += 1
            except SystemExit:
                continue
    return changes


def rotate_weekly_review(plans: dict, weekly: dict | None) -> bool:
    if not weekly:
        return False
    current = plans.get("weekly_review") or {}
    fields = ("reviewed_on", "summary", "new_leads", "reclassified", "unresolved")
    if all(current.get(field) == weekly.get(field) for field in fields):
        return False
    if current.get("reviewed_on"):
        history = plans.setdefault("weekly_review_history", [])
        if not any(item.get("reviewed_on") == current.get("reviewed_on") for item in history):
            history.append({field: current.get(field, "") for field in fields})
            del history[:-HISTORY_CAP]
    plans["weekly_review"] = {field: str(weekly.get(field) or "") for field in fields}
    return True


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--force", action="store_true", help="同周重复应用（仅调试用）")
    args = parser.parse_args(argv)
    if args.dry_run == args.apply:
        parser.error("choose exactly one of --dry-run or --apply")

    if not QUEUE.exists():
        print("[ingest] 本周尚无调研队列文件，跳过")
        return 0
    queue = read(QUEUE)
    plans = read(PLANS)
    units = read(UNITS)
    week = str(queue.get("week_of") or "")
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", week):
        raise SystemExit("[ingest] week_of 必须是 YYYY-MM-DD")

    revision = int(queue.get("revision") or 1)
    log = plans.setdefault("ingest_log", [])
    applied = any(item.get("week_of") == week and int(item.get("revision") or 1) == revision
                  for item in log) and not args.force
    if applied:
        print(f"[ingest] {week}（revision {revision}）已入库，跳过（幂等）")
        return 0

    changes = merge_evidence(plans, queue, units, args.force)
    weekly_changed = rotate_weekly_review(plans, queue.get("weekly_review"))
    if changes["errors"]:
        print(json.dumps(changes, ensure_ascii=False, indent=2))
        raise SystemExit("[ingest] 队列校验失败，未写入")

    now = datetime.now(timezone(timedelta(hours=8)))
    log.append({
        "week_of": week,
        "revision": revision,
        "applied_at": now.isoformat(timespec="seconds"),
        "source": queue.get("source") or "doubao-weekly-research",
        "added": changes["added"],
        "updated": changes["updated"],
        "linked_unit_ids": changes["linked"],
        "weekly_review": weekly_changed,
    })
    print(json.dumps({"week_of": week, "revision": revision, **changes, "weekly_review_rotated": weekly_changed}, ensure_ascii=False, indent=2))
    if args.apply:
        write(PLANS, plans)
        print(f"[ingest] 已写入 {PLANS.relative_to(ROOT)}；position_evidence={len(plans['position_evidence'])}，"
              f"weekly_review_history={len(plans.get('weekly_review_history', []))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
