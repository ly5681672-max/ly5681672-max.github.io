import copy
import json
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import career_weekly_ingest as mod


class WeeklyIntakeTests(unittest.TestCase):
    def setUp(self):
        self.units = {"units": [{"id": "one", "name": "Example One"}, {"id": "two", "name": "Example Two"}]}
        self.plans = {"position_evidence": [], "excluded_position_evidence": [], "weekly_review_history": []}
        self.row = {field: "verified source text (test only)" for field in mod.REQUIRED}
        self.row.update(id="role-1", unit="Example One", unit_id="one", position="Catalyst research",
                        reviewed_on="2026-12-28", source_url="https://example.org/role",
                        review_track="investigate", group="listed")

    def queue(self, source, row, revision=1):
        return {"week_of": "2026-12-28", "revision": revision, "source": source,
                "position_evidence": [row], "weekly_review": {
                    "reviewed_on": "2026-12-28", "summary": source, "new_leads": row["id"],
                    "reclassified": "none", "unresolved": "test only"}}

    def test_same_week_same_revision_different_sources(self):
        a = self.queue("doubao-weekly-research", self.row)
        b = self.queue("chatgpt-weekly-research", dict(self.row, id="role-2", position="Kinetics"))
        self.assertTrue(mod.process(self.plans, self.units, [a, b]))
        self.assertEqual({r["id"] for r in self.plans["position_evidence"]}, {"role-1", "role-2"})
        self.assertEqual(len(self.plans["ingest_log"]), 2)
        self.assertEqual(len(self.plans["weekly_review_history"]), 1)
        snapshot = copy.deepcopy(self.plans)
        self.assertFalse(mod.process(self.plans, self.units, [a, b]))
        self.assertEqual(self.plans, snapshot)

    def test_changed_batch_requires_new_revision(self):
        q = self.queue("doubao-weekly-research", self.row)
        mod.process(self.plans, self.units, [q])
        with self.assertRaises(ValueError):
            mod.process(self.plans, self.units, [dict(q, position_evidence=[dict(self.row, position="Different")])])

    def test_duplicate_cross_channel_does_not_block_unrelated_new_role(self):
        mod.merge(self.plans, {"position_evidence": [self.row]}, self.units)
        same = dict(self.row, id="mirror", source_url="https://other.example/role")
        new = dict(self.row, id="role-2", position="Kinetics")
        result = mod.merge(self.plans, {"position_evidence": [same, new]}, self.units)
        self.assertEqual(result["added"], ["role-2"])
        self.assertEqual(result["duplicates"][0]["existing_id"], "role-1")
        self.assertFalse(result["errors"])
        self.assertEqual(len(self.plans["position_evidence"]), 2)

    def test_distinct_recruitment_windows_remain_distinct(self):
        first = dict(self.row, application_start="2026-11-01", application_deadline="2026-12-01")
        second = dict(first, id="role-2", application_start="2026-12-02", application_deadline="2026-12-31")
        result = mod.merge(self.plans, {"position_evidence": [first, second]}, self.units)
        self.assertEqual(result["added"], ["role-1", "role-2"])

    def test_same_title_and_portal_different_employers(self):
        b = dict(self.row, id="role-2", unit="Example Two", unit_id="two")
        self.assertEqual(mod.merge(self.plans, {"position_evidence": [self.row, b]}, self.units)["added"], ["role-1", "role-2"])

    def test_mismatched_company_id_rejected(self):
        for uid in ("two", "missing"):
            self.assertTrue(mod.merge(self.plans, {"position_evidence": [dict(self.row, unit_id=uid)]}, self.units)["errors"])
        self.assertEqual(self.plans["position_evidence"], [])

    def test_invalid_update_never_mutates_old_role(self):
        mod.merge(self.plans, {"position_evidence": [self.row]}, self.units)
        snapshot = copy.deepcopy(self.plans)
        for change in ({"professional_fit_verified": True, "review_track": "backup"},
                       {"unit_id": "two"}, {"position": ""}, {"source_url": "http://example.org"},
                       {"reviewed_on": "2026-02-30"}, {"salary": ""}):
            result = mod.merge(self.plans, {"position_evidence_update": [dict(change, id="role-1")]}, self.units)
            self.assertTrue(result["errors"], change)
            self.assertEqual(self.plans, snapshot)

    def test_valid_update_and_identity_conflict(self):
        mod.merge(self.plans, {"position_evidence": [self.row]}, self.units)
        result = mod.merge(self.plans, {"position_evidence_update": [{"id": "role-1", "salary": "not disclosed"}]}, self.units)
        self.assertEqual(result["updated"], ["role-1"])
        result = mod.merge(self.plans, {"position_evidence": [dict(self.row, position="unrelated")]}, self.units)
        self.assertTrue(result["errors"])

    def test_existing_legacy_batch_dry_run_keeps_data(self):
        queue = self.queue("doubao-weekly-research", self.row)
        self.plans["ingest_log"] = [{"source": "doubao-weekly-research", "week_of": "2026-12-28"}]
        before = copy.deepcopy(self.plans)
        self.assertFalse(mod.process(self.plans, self.units, [queue]))
        self.assertEqual(before, self.plans)

    def test_separate_files_apply_on_disk_without_overwriting_each_other(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            plans, units, legacy = [root / n for n in ("plans.json", "units.json", "legacy.json")]
            queues = root / "queues"
            queues.mkdir()
            mod.save(plans, self.plans)
            mod.save(units, self.units)
            for source, row in (("doubao-weekly-research", self.row),
                                ("chatgpt-weekly-research", dict(self.row, id="role-2", position="Kinetics"))):
                mod.save(queues / (source + "-2026-12-28-r1.json"), self.queue(source, row))
            with patch.multiple(mod, PLANS=plans, UNITS=units, QUEUE=legacy, QUEUE_DIR=queues):
                mod.main(["--apply"])
                before = plans.read_bytes()
                mod.main(["--apply"])
            self.assertEqual(plans.read_bytes(), before)
            self.assertEqual(len(mod.load(plans)["position_evidence"]), 2)
            self.assertEqual(len(list(queues.glob("*.json"))), 2)

    def test_invalid_batch_no_persist(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = pathlib.Path(tmp)
            plans, units, queue = [root / n for n in ("plans.json", "units.json", "queue.json")]
            mod.save(plans, self.plans)
            mod.save(units, self.units)
            mod.save(queue, self.queue("doubao-weekly-research", dict(self.row, unit_id="two")))
            before = plans.read_bytes()
            with patch.multiple(mod, PLANS=plans, UNITS=units, QUEUE=queue, QUEUE_DIR=root / "queues"):
                with self.assertRaises(SystemExit):
                    mod.main(["--apply"])
            self.assertEqual(plans.read_bytes(), before)

    def test_older_report_does_not_replace_newest(self):
        mod.rotate(self.plans, self.queue("new", self.row)["weekly_review"], "new")
        old = dict(self.plans["weekly_review"], reviewed_on="2026-12-21", summary="old")
        mod.rotate(self.plans, old, "old")
        self.assertEqual(self.plans["weekly_review"]["reviewed_on"], "2026-12-28")
        self.assertEqual(self.plans["weekly_review_history"][0]["reviewed_on"], "2026-12-21")


if __name__ == "__main__":
    unittest.main()
