#!/usr/bin/env python3
"""Fill missing calendar archives before building; never infer recruitment dates."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "_data"


def sync(plans, targets, config):
    calendar = plans["annual_application_calendar"]
    companies = calendar["companies"]
    added = []

    def ensure(field, key, name, group, source, preferred_id):
        matches = [c for c in companies if key in c.get(field, [])]
        if len(matches) > 1:
            raise ValueError(f"Duplicate calendar mapping: {field} {key}")
        if matches:
            return
        # Exact identity only. Never merge a subsidiary into a group by fuzzy name.
        matches = [c for c in companies if c["id"] == preferred_id or
                   (c["name"] == name and c["group"] == group)]
        if len(matches) > 1:
            raise ValueError(f"Ambiguous calendar identity: {name}")
        if matches:
            c = matches[0]
            if c["group"] != group:
                raise ValueError(f"Calendar group mismatch: {name}")
        else:
            if not source:
                raise ValueError(f"Missing source for calendar archive: {name}")
            c = dict(id=preferred_id, name=name, group=group, monitor_url=source,
                     prepare_mmdd=[], basis="已纳入关注；历年网申起止日期待核实，不代表在招。",
                     history=[], unit_ids=[], plan_ids=[], employer_names=[])
            companies.append(c)
        c.setdefault(field, []).append(key)
        added.append((field, key))

    for unit in targets["units"]:
        sources = unit.get("sources", [])
        source = next((s["url"] for s in sources if s.get("url") and
                       any(t in s.get("label", "") for t in ("招聘", "校招", "人才", "加入团队"))), "")
        source = source or next((s["url"] for s in sources if s.get("url")), "")
        ensure("unit_ids", unit["id"], unit["name"], unit["group"], source, unit["id"])
    for plan in plans["records"]:
        ensure("plan_ids", plan["id"], plan["name"], plan["group"],
               plan.get("monitor_url") or plan.get("evidence_url"), plan["id"])
    for group in config["employer_groups"]:
        for employer in group.get("companies", []):
            name = employer["name"]
            key = "employer-" + hashlib.sha256(name.encode()).hexdigest()[:16]
            ensure("employer_names", name, name, group["id"],
                   employer.get("careers") or employer.get("evidence"), key)
    return added


def read(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def main():
    path = DATA / "career_recruitment_plans.json"
    plans = read(path.name)
    added = sync(plans, read("career_target_units.json"), read("career_job_sources.json"))
    if added:
        path.write_text(json.dumps(plans, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Calendar synchronization:", len(added), "new mappings;", len(plans["annual_application_calendar"]["companies"]), "archives")
    for field, key in added:
        print(field, key)


if __name__ == "__main__":
    main()
