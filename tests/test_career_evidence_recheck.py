import copy
import pathlib
import sys
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import career_evidence_recheck as mod


class EvidenceReconcileTests(unittest.TestCase):
    def setUp(self):
        self.config = mod.read(mod.SOURCES)
        self.url = "https://job.sinopec.com/example-test-only"
        self.title = "广州催化剂设计研发博士校园招聘"
        self.quote = "负责催化剂设计与DFT计算"
        self.body = self.title + " " + self.quote + " 报名时间：2026年11月1日至2026年12月31日"
        self.row = {"id": "role-fixture", "unit_id": "one", "unit": "Example",
                    "position": "催化剂设计与DFT计算", "source_url": "https://example.org/third-party",
                    "official_notice_url": self.url, "notice_title": self.title,
                    "professional_fit_verified": True, "review_track": "investigate",
                    "fit_evidence_quote": self.quote, "personal_advantage": "DFT",
                    "reviewed_on": "2026-12-20"}
        self.plans = {"position_evidence": [self.row]}
        self.units = {"units": [{"id": "one"}]}
        self.now = datetime(2026, 12, 28, tzinfo=timezone.utc)
        self.old = {"id": "search-id", "matched_role_id": self.row["id"], "official_notice_url": self.url,
                    "matched_position": self.row["position"], "professional_fit_verified": True,
                    "recruitment_status": "ANNOUNCED_OPEN", "employer_group": "soe"}
        self.unrelated = {"id": "other-role", "matched_role_id": "different-role",
                          "official_notice_url": self.url, "matched_position": "Other role",
                          "employer_group": "soe", "recruitment_status": "ANNOUNCED_OPEN"}

    def run_check(self, jobs, body=None, failure=None):
        feed = {"jobs": copy.deepcopy(jobs), "group_counts": {"soe": 999}}
        with patch.object(mod.ucj, "fetch_official_notice",
                          return_value=(self.url, self.title, body or self.body), side_effect=failure):
            return mod.recheck(self.plans, self.units, feed, self.config, self.now)

    def test_real_original_gate_promotes_deduplicates_and_updates_stats(self):
        data, summary = self.run_check([self.old, dict(self.old, id="paid-id"), self.unrelated])
        self.assertEqual(summary["promoted"], ["ev-role-fixture"])
        self.assertEqual({j["id"] for j in data["jobs"]}, {"ev-role-fixture", "other-role"})
        self.assertEqual(data["group_counts"]["soe"], 2)
        job = next(j for j in data["jobs"] if j["id"] == "ev-role-fixture")
        self.assertEqual(job["unit_id"], "one")
        self.assertEqual(job["verified_at"], self.now.isoformat(timespec="seconds"))
        self.assertEqual(job["publication_date"], "")  # not the research date
        self.assertTrue(job["professional_fit_verified"])
        again, _ = self.run_check(data["jobs"])
        self.assertEqual({j["id"] for j in again["jobs"]}, {"ev-role-fixture", "other-role"})
        self.assertEqual(len(again["jobs"]), 2)

    def test_closed_or_unreadable_removes_old_active_but_preserves_other_role(self):
        for body, failure in ((self.body + " 报名已截止", None), (None, OSError("offline")),
                              (self.body.replace("12月31日", "12月15日"), None)):
            data, _ = self.run_check([self.old, dict(self.old, id="ev-role-fixture"), self.unrelated], body, failure)
            self.assertEqual([j["id"] for j in data["jobs"]], ["other-role"])
            self.assertEqual(data["group_counts"]["soe"], 1)
            self.assertFalse(data["evidence_notice_checks"]["role-fixture"]["promoted_job_id"])
            self.assertEqual(len(self.plans["position_evidence"]), 1)

    def test_missing_professional_fit_not_promoted(self):
        self.row["professional_fit_verified"] = False
        data, _ = self.run_check([self.old])
        self.assertEqual(data["jobs"], [])
        self.assertEqual(data["evidence_notice_checks"]["role-fixture"]["reason"], "professional_fit_unverified")

    def test_quote_no_longer_present_is_not_promoted(self):
        data, _ = self.run_check([self.old], self.body.replace(self.quote, "其他研发任务"))
        self.assertEqual(data["jobs"], [])

    def test_reconcile_removes_orphaned_evidence_generated_job(self):
        data = mod.reconcile({"jobs": [{"id": "ev-removed-role"}, self.unrelated]}, [], {}, [], self.config)
        self.assertEqual(data["jobs"], [self.unrelated])

    def test_unlinked_discovery_duplicate_by_exact_url_and_role(self):
        old = dict(self.old)
        del old["matched_role_id"]
        data, _ = self.run_check([old, self.unrelated])
        self.assertEqual({j["id"] for j in data["jobs"]}, {"ev-role-fixture", "other-role"})


if __name__ == "__main__":
    unittest.main()
