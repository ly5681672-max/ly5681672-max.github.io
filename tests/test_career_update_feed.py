import sys
import unittest
import tempfile
from datetime import datetime, timezone
from pathlib import Path
import json
import subprocess

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from career_update_feed import rows, diff, build

def datum(status="待核实", reviewed="2026-12-25", deadline=None):
    return {"career_recruitment_plans": {"position_evidence": [
        {"id": "r1", "unit": "甲公司", "unit_id": "u1", "position": "催化研发", "status": status,
         "reviewed_on": reviewed, "application_deadline": deadline}
    ]}, "career_job_updates": {"jobs": [], "generated_at": reviewed},
    "career_target_units": {"units": [{"id": "u1", "name": "甲公司", "status": "跟踪", "checked_at": reviewed}]},
    "career_counselor_jobs": {"jobs": []}, "tracking": "公开跟进记录"}

class TestCareerChanges(unittest.TestCase):
    def test_alumni_public_destination_changes(self):
        before = {"career_alumni_watch": {"checked_on": "2026-12-30", "destinations": [
            {"id": "alumni1", "employer": "研究院", "city": "广州", "role": "待核实",
             "source_url": "https://example.org/alumni"}]}}
        after = json.loads(json.dumps(before))
        after["career_alumni_watch"]["checked_on"] = "2026-12-31"
        self.assertEqual(diff(rows(before), rows(after), "b", "t"), [])
        after["career_alumni_watch"]["destinations"][0]["role"] = "研究员"
        changes = diff(rows(before), rows(after), "b", "t")
        self.assertEqual(len(changes), 1)
        self.assertEqual(changes[0]["modules"], ["alumni"])
        self.assertEqual(changes[0]["url"], "/career-planning/#alumni-alumni1")
    def test_timestamp_only(self):
        self.assertEqual(diff(rows(datum()), rows(datum(reviewed="2026-12-26")), "a", "t"), [])
    def test_status_and_date(self):
        result = diff(rows(datum()), rows(datum("已截止", deadline="2027-01-02")), "a", "t")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["kind"], "change")
        self.assertIn("截止日期", result[0]["detail"])
        self.assertIn("待核实 → 已截止", result[0]["detail"])
        self.assertEqual(set(result[0]["modules"]), {"jobs", "archive"})
    def test_linked_job_dedup(self):
        after = datum("在招")
        after["career_job_updates"]["jobs"] = [{"id": "a", "matched_role_id": "r1", "matched_position": "催化研发",
            "recruitment_status": "ANNOUNCED_OPEN", "professional_fit_verified": True, "application_deadline": "2027-01-01"}]
        result = diff(rows(datum()), rows(after), "a", "t")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["key"], "job:r1")
        self.assertIn("job-a", result[0]["aliases"])
    def test_distinct_roles_same_employer(self):
        after = datum()
        after["career_recruitment_plans"]["position_evidence"].append(
            {"id": "r2", "unit": "甲公司", "unit_id": "u1", "position": "工程研发", "status": "待核实"})
        change = diff(rows(datum()), rows(after), "a", "t")
        self.assertEqual([x["key"] for x in change], ["job:r2"])
    def test_counselor_calendar_prepare_and_tracking(self):
        after = datum()
        after["career_counselor_jobs"]["jobs"] = [{"id": "school", "employer": "学校", "position": "辅导员", "status": "待核实"}]
        after["career_recruitment_plans"]["annual_application_calendar"] = {"companies": [{"id": "u1", "name": "甲公司",
            "history": [{"id": "batch", "cohort": 2027, "application_start": "2026-09-01"}]}]}
        after["career_interview"] = {"items": [{"id": "q1", "topic": "测试", "question": "新题"}]}
        after["tracking"] = "个人更新内容"
        changed = diff(rows(datum()), rows(after), "a", "t")
        self.assertEqual(set(x["modules"][0] for x in changed), {"counselor", "calendar", "prepare", "tracking"})
        self.assertNotIn("个人更新内容", json.dumps(changed, ensure_ascii=False))
    def test_remove(self):
        after = datum()
        after["career_recruitment_plans"]["position_evidence"] = []
        e = diff(rows(datum()), rows(after), "a", "t")[0]
        self.assertEqual(e["kind"], "removed")
        self.assertIn("不推定招聘取消", e["detail"])
    def test_private_ignored(self):
        after = datum()
        after["private_research"] = {"secret": "DO NOT PUBLISH"}
        self.assertEqual(diff(rows(datum()), rows(after), "a", "t"), [])
    def test_history_and_stable_ids(self):
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            def git(*args):
                subprocess.run(["git", "-C", td, *args], check=True, capture_output=True)
            git("init")
            git("config", "user.email", "test@example.invalid")
            git("config", "user.name", "Test")
            data_path = repo / "_data" / "career_recruitment_plans.json"
            data_path.parent.mkdir()
            for i, d in enumerate([datum(), datum(reviewed="2026-12-26"), datum("已截止")]):
                data_path.write_text(json.dumps(d["career_recruitment_plans"], ensure_ascii=False), encoding="utf-8")
                git("add", ".")
                git("commit", "-m", str(i))
            result = build(repo)
            self.assertEqual(len(result["events"]), 1)
            self.assertEqual(result, build(repo))
            self.assertEqual(result["events"][0]["kind"], "change")

    def test_more_than_120_commits_preserves_actual_history(self):
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td)
            def git(*args):
                subprocess.run(["git", "-C", td, *args], check=True, capture_output=True)
            git("init")
            git("config", "user.email", "test@example.invalid")
            git("config", "user.name", "Test")
            data_path = repo / "_data" / "career_recruitment_plans.json"
            data_path.parent.mkdir()
            # One real change early, followed by 123 pure refreshes.
            for i in range(125):
                d = datum("待核实" if i == 0 else "已截止", reviewed=f"2026-12-26-{i}")
                data_path.write_text(json.dumps(d["career_recruitment_plans"], ensure_ascii=False), encoding="utf-8")
                git("add", ".")
                git("commit", "-m", str(i))
            result = build(repo)
            self.assertEqual(result["status"], "ok")
            self.assertEqual(len(result["events"]), 1)
            self.assertEqual(result["events"][0]["kind"], "change")

if __name__ == "__main__":
    unittest.main()
