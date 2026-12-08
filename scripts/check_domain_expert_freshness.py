#!/usr/bin/env python3
"""Check Beijing-day freshness and isolate the academic retrieval chain."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BEIJING = timezone(timedelta(hours=8))
DATA = ("domain_expert_updates.json", "domain_expert_milestone_candidates.json")
ACADEMIC_CHAIN = (
    ".github/workflows/domain-experts-monitor.yml",
    ".github/workflows/domain-experts-public-acceptance.yml",
    ".github/workflows/sync-publications.yml",
    "scripts/sync_domain_experts.py",
    "scripts/discover_domain_expert_milestones.py",
    "scripts/verify_domain_expert_milestones.py",
    "scripts/sync_domain_expert_pronunciations.py",
    "scripts/sync_publications.py",
    "scripts/check_live_domain_experts.py",
    "scripts/check_domain_expert_research_profiles.py",
)

def freshness_errors(root=ROOT, now=None):
    now = now or datetime.now(timezone.utc)
    today = now.astimezone(BEIJING).date()
    errors = []
    for name in DATA:
        try:
            data = json.loads((root / "_data" / name).read_text(encoding="utf-8"))
            stamp = datetime.fromisoformat(data["generated_at"].replace("Z", "+00:00"))
            if stamp.tzinfo is None or stamp > now or stamp.astimezone(BEIJING).date() != today:
                errors.append(f"{name}: not generated today (Beijing): {stamp}")
            key = "papers" if name == DATA[0] else "candidates"
            if not isinstance(data[key], list):
                errors.append(f"{name}: invalid {key}")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            errors.append(f"{name}: {exc}")
    return errors

def isolation_errors(root=ROOT):
    errors = []
    for name in ACADEMIC_CHAIN:
        try:
            if "deepseek" in (root / name).read_text(encoding="utf-8").lower():
                errors.append(f"{name}: prohibited provider reference in academic chain")
        except OSError as exc:
            errors.append(f"{name}: {exc}")
    return errors

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--require-today", action="store_true")
    p.add_argument("--check-isolation", action="store_true")
    a = p.parse_args()
    errors = []
    if a.require_today:
        errors.extend(freshness_errors())
    if a.check_isolation:
        errors.extend(isolation_errors())
    if errors:
        raise SystemExit("; ".join(errors))
    print("PASS requested academic freshness/isolation checks")

if __name__ == "__main__":
    main()
