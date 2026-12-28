#!/usr/bin/env python3
"""Merge independent weekly research queues into durable evidence assets.

Legacy _data/career_weekly_ingest_queue.json stays supported. New producers
write immutable files under _data/career_weekly_ingest_queues/.
Daily active notices are produced only by the official verification pipeline.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "_data" / "career_weekly_ingest_queue.json"
QUEUE_DIR = ROOT / "_data" / "career_weekly_ingest_queues"
PLANS = ROOT / "_data" / "career_recruitment_plans.json"
UNITS = ROOT / "_data" / "career_target_units.json"
REVIEW_FIELDS = ("reviewed_on", "summary", "new_leads", "reclassified", "unresolved")
REQUIRED = ("id", "unit", "unit_id", "position", "location", "degree", "source_url", "reviewed_on",
            "demand", "match", "gap", "status", "grade", "source_kind", "reaction_fit", "method_fit",
            "fit_summary", "eligibility", "education_requirement", "salary", "growth")
URL_FIELDS = ("source_url", "monitor_url", "salary_source", "education_source", "growth_source",
              "technical_source", "official_notice_url")
TRACKS = {"investigate", "backup", "low", "pending_scope", "parttime"}
GROUPS = {"soe", "foreign", "listed", "research", "postdoc", "parttime"}
SOURCE_NAME = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
ID_PATTERN = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]*$")


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def save(path, data):
    path = Path(path)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary.replace(path)


def norm(value):
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", str(value or ""))).casefold()


def parent_name(name):
    return str(name or "").split(" · ", 1)[0].strip()


def short_name(name):
    return re.split(r"[（(]", parent_name(name))[0].strip()


def names(name):
    return {norm(name), norm(parent_name(name)), norm(short_name(name))} - {""}


def valid_date(value):
    try:
        return isinstance(value, str) and date.fromisoformat(value).isoformat() == value
    except ValueError:
        return False


def canonical_url(value):
    """Normalize host case, trailing slash and fragment; keep query identity."""
    try:
        url = urlsplit(str(value or ""))
        if (url.scheme != "https" or not url.hostname or url.username or url.password
                or any(c.isspace() for c in str(value))):
            return ""
        return urlunsplit(("https", url.netloc.lower(), url.path.rstrip("/") or "/", url.query, ""))
    except ValueError:
        return ""


def unit_index(units):
    by_id, by_name = {}, {}
    for unit in units.get("units", []):
        by_id[unit["id"]] = unit
        for key in names(unit.get("name")):
            by_name.setdefault(key, set()).add(unit["id"])
    return by_id, by_name


def resolve_unit_id(row, by_id, by_name):
    explicit = str(row.get("unit_id") or "").strip()
    exact = by_name.get(norm(row.get("unit")), set())
    hits = exact or set().union(*(by_name.get(key, set()) for key in names(row.get("unit"))))
    if explicit:
        if explicit not in by_id:
            raise ValueError(f"未知 unit_id: {explicit}")
        if explicit not in hits:
            raise ValueError(f"unit_id 与单位名称不一致: {row.get('unit')} -> {explicit}")
        return explicit
    if len(hits) == 1:
        return next(iter(hits))
    raise ValueError(f"无法绑定唯一 unit_id: {row.get('unit')} -> {sorted(hits)}")


def validate(row, excluded_ids=()):
    errors = []
    for field in REQUIRED:
        if not isinstance(row.get(field), str) or not row[field].strip():
            errors.append(f"缺字段 {field}")
    if not ID_PATTERN.fullmatch(str(row.get("id") or "")):
        errors.append("id 格式不合法")
    if row.get("id") in excluded_ids:
        errors.append("id 与排除岗位冲突")
    for field in URL_FIELDS:
        if row.get(field) and not canonical_url(row[field]):
            errors.append(f"{field} 必须是 https 绝对链接")
    for field in ("reviewed_on", "publication_date", "application_start", "application_deadline"):
        if row.get(field) and not valid_date(row[field]):
            errors.append(f"{field} 必须是有效 YYYY-MM-DD")
    if valid_date(row.get("application_start")) and valid_date(row.get("application_deadline")):
        if row["application_start"] > row["application_deadline"]:
            errors.append("报名起止日期顺序错误")
    if "professional_fit_verified" in row and type(row["professional_fit_verified"]) is not bool:
        errors.append("professional_fit_verified 必须为布尔值")
    if row.get("professional_fit_verified") is True:
        for field in ("fit_evidence_quote", "notice_title", "personal_advantage"):
            if not str(row.get(field) or "").strip():
                errors.append(f"professional_fit_verified=true 需要 {field}")
        if row.get("review_track") != "investigate":
            errors.append("professional_fit_verified=true 仅允许 review_track=investigate")
    if row.get("review_track") not in TRACKS:
        errors.append(f"review_track 取值不合法: {row.get('review_track')}")
    if row.get("group") not in GROUPS:
        errors.append(f"group 必须在页面可渲染分组内: {row.get('group')}")
    if row.get("consideration_eligible") is True and (
        not row.get("overlap_basis") or row.get("overlap_level") not in ("A", "B", "C")
    ):
        errors.append("条件性考虑必须保留重合依据")
    if row.get("ai_catalysis_focus") and not row.get("ai_fit"):
        errors.append("AI 专项需要 ai_fit")
    if row.get("technical_basis"):
        for f in ("review_class", "technical_basis", "deliverable", "compensation_check", "application_route"):
            if not row.get(f):
                errors.append(f"深度岗位证据缺字段 {f}")
    return errors


def batch(row):
    """Use actual recruitment evidence, never the research/review date."""
    if row.get("application_start") and row.get("application_deadline"):
        return ("window", row["application_start"], row["application_deadline"])
    if row.get("recruitment_batch"):
        return ("batch", norm(row["recruitment_batch"]))
    if row.get("publication_date"):
        return ("publication", row["publication_date"])
    return ()


def duplicate(row, evidence, by_id, by_name):
    title = norm(row.get("position"))
    for old in evidence:
        if old.get("id") == row.get("id"):
            continue
        if norm(old.get("position")) != title:
            continue
        old_unit = old.get("unit_id")
        if not old_unit:
            try:
                old_unit = resolve_unit_id(old, by_id, by_name)
            except ValueError:
                pass
        if old_unit != row.get("unit_id"):
            continue
        # Same role and known different batches may coexist, even on a reused URL.
        a, b = batch(row), batch(old)
        if a and b and a[0] == b[0] and a != b:
            continue
        return old["id"]
    return None


def merge(plans, queue, units):
    by_id, by_name = unit_index(units)
    evidence = plans.setdefault("position_evidence", [])
    excluded = {r["id"] for r in plans.get("excluded_position_evidence", []) if r.get("id")}
    result = {"added": [], "updated": [], "linked": [], "duplicates": [], "errors": []}

    def reject(row, errors):
        result["errors"].append({"id": row.get("id"), "errors": errors})

    def prepare(row):
        try:
            row["unit_id"] = resolve_unit_id(row, by_id, by_name)
        except ValueError as exc:
            return [str(exc)]
        return validate(row, excluded)

    for raw in queue.get("position_evidence") or []:
        row = dict(raw)
        row.setdefault("status", "公告原文已记录；报名状态待每日监测复核")
        row.setdefault("eligibility", "个人资格待本人复核")
        row.setdefault("consolidated_standard", "D-待核实")
        errors = prepare(row)
        if errors:
            reject(row, errors)
            continue
        current = next((r for r in evidence if r["id"] == row["id"]), None)
        if current is not None:
            if (current.get("unit_id") == row["unit_id"] and norm(current.get("position")) == norm(row["position"])
                    and canonical_url(current.get("source_url")) == canonical_url(row.get("source_url"))
                    and (not batch(current) or not batch(row) or batch(current) == batch(row))):
                result["duplicates"].append({"incoming_id": row["id"], "existing_id": current["id"], "source_url": row["source_url"]})
            else:
                reject(row, ["id 已被其他岗位使用；请使用明确的 position_evidence_update"])
            continue
        existing_id = duplicate(row, evidence, by_id, by_name)
        if existing_id:
            # The immutable input batch and concrete duplicate record remain auditable.
            result["duplicates"].append({"incoming_id": row["id"], "existing_id": existing_id, "source_url": row["source_url"]})
            continue
        row["ingested_by"] = "weekly-ingest"
        evidence.append(row)
        result["added"].append(row["id"])

    for patch in queue.get("position_evidence_update") or []:
        current = next((r for r in evidence if r["id"] == patch.get("id")), None)
        if current is None:
            reject(patch, ["更新目标不存在"])
            continue
        candidate = dict(current, **patch)
        # Validate the entire merged row before mutating the stored record.
        errors = prepare(candidate)
        if errors:
            reject(candidate, errors)
            continue
        if duplicate(candidate, evidence, by_id, by_name):
            reject(candidate, ["更新后与其他岗位重复"])
            continue
        candidate["ingested_by"] = "weekly-ingest"
        if current != candidate:
            current.clear()
            current.update(candidate)
            result["updated"].append(candidate["id"])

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


def rotate(plans, weekly, source):
    if not weekly:
        return False
    if not valid_date(weekly.get("reviewed_on")) or any(not isinstance(weekly.get(f), str) for f in REVIEW_FIELDS):
        raise ValueError("weekly_review 需要有效日期及完整摘要字段")
    current = plans.get("weekly_review") or {}
    incoming = {f: weekly[f] for f in REVIEW_FIELDS}
    incoming["source"] = source
    if all(current.get(f) == incoming[f] for f in REVIEW_FIELDS):
        return False
    history = plans.setdefault("weekly_review_history", [])

    def archive(row):
        if row.get("reviewed_on") and not any(all(h.get(f) == row.get(f) for f in REVIEW_FIELDS) for h in history):
            history.append(dict(row))

    if current.get("reviewed_on", "") > incoming["reviewed_on"]:
        archive(incoming)
    else:
        archive(current)
        plans["weekly_review"] = incoming
    return True


def queue_identity(queue):
    source = queue.get("source") or "doubao-weekly-research"
    week = queue.get("week_of")
    revision = queue.get("revision", 1)
    if not isinstance(source, str) or not SOURCE_NAME.fullmatch(source):
        raise ValueError("source 必须为稳定的来源标识")
    if not valid_date(week):
        raise ValueError("week_of 必须是有效 YYYY-MM-DD")
    if type(revision) is not int or revision < 1:
        raise ValueError("revision 必须为正整数")
    return source, week, revision


def process(plans, units, queues):
    log = plans.setdefault("ingest_log", [])
    changed = False
    for queue in sorted(queues, key=lambda q: (queue_identity(q)[1], queue_identity(q)[0], queue_identity(q)[2])):
        source, week, revision = queue_identity(queue)
        fingerprint = hashlib.sha256(json.dumps(queue, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
        done = next((e for e in log if (e.get("source") or "doubao-weekly-research", e.get("week_of"), int(e.get("revision") or 1))
                     == (source, week, revision)), None)
        if done:
            if done.get("queue_sha256") and done["queue_sha256"] != fingerprint:
                raise ValueError(f"{source} {week} revision {revision} 已入库但内容不同；请增加版本号")
            print(f"[ingest] {source} {week} revision {revision} 已入库，跳过")
            continue
        result = merge(plans, queue, units)
        if result["errors"]:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            raise ValueError("队列校验失败，未写入")
        rotated = rotate(plans, queue.get("weekly_review"), source)
        log.append({
            "week_of": week, "revision": revision, "source": source, "queue_sha256": fingerprint,
            "applied_at": datetime.now(timezone(timedelta(hours=8))).isoformat(timespec="seconds"),
            "added": result["added"], "updated": result["updated"], "duplicates": result["duplicates"],
            "linked_unit_ids": len(result["linked"]), "weekly_review": rotated,
        })
        changed = True
        print(json.dumps({"source": source, "week_of": week, "revision": revision, **result,
                          "weekly_review_rotated": rotated}, ensure_ascii=False, indent=2))
    return changed


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    if args.dry_run == args.apply:
        parser.error("choose exactly one of --dry-run or --apply")
    paths = ([QUEUE] if QUEUE.exists() else []) + sorted(QUEUE_DIR.glob("*.json"))
    if not paths:
        print("[ingest] 无调研队列文件，跳过")
        return 0
    plans, units = load(PLANS), load(UNITS)
    try:
        changed = process(plans, units, [load(p) for p in paths])
    except ValueError as exc:
        raise SystemExit(f"[ingest] {exc}") from exc
    if args.apply and changed:
        save(PLANS, plans)
        print(f"[ingest] evidence={len(plans['position_evidence'])} history={len(plans.get('weekly_review_history', []))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
