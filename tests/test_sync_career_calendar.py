import copy
import unittest

from scripts.sync_career_calendar import sync


class SyncCareerCalendarTests(unittest.TestCase):
    def setUp(self):
        self.batch = dict(id="group-2027", application_start="2026-09-24")
        self.plans = {
            "annual_application_calendar": {"companies": [
                dict(id="group", name="Group", group="soe", monitor_url="https://example.com",
                     history=[self.batch], unit_ids=[], plan_ids=["group-plan"], employer_names=[])
            ]},
            "records": [dict(id="group-plan", name="Group", group="soe", monitor_url="https://example.com")],
        }
        self.targets = {"units": [
            dict(id="local", name="Local subsidiary", group="soe", sources=[
                dict(label="官网", url="https://example.com"),
                dict(label="招聘", url="https://example.com/jobs")])
        ]}
        self.config = {"employer_groups": [dict(id="soe", companies=[])]}

    def test_new_target_preserves_history_and_is_idempotent(self):
        before = copy.deepcopy(self.plans["annual_application_calendar"]["companies"][0])
        self.assertEqual(sync(self.plans, self.targets, self.config), [("unit_ids", "local")])
        rows = self.plans["annual_application_calendar"]["companies"]
        self.assertEqual(rows[0], before)
        self.assertEqual(rows[1]["history"], [])
        self.assertEqual(rows[1]["monitor_url"], "https://example.com/jobs")
        self.assertEqual(sync(self.plans, self.targets, self.config), [])

    def test_new_plan_and_employer_reuse_exact_target(self):
        self.plans["records"].append(dict(id="local-plan", name="Local subsidiary", group="soe",
                                          monitor_url="https://example.com/jobs"))
        self.config["employer_groups"][0]["companies"].append(
            dict(name="Local subsidiary", careers="https://example.com/jobs"))
        self.assertEqual(len(sync(self.plans, self.targets, self.config)), 3)
        rows = self.plans["annual_application_calendar"]["companies"]
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1]["plan_ids"], ["local-plan"])
        self.assertEqual(rows[1]["employer_names"], ["Local subsidiary"])
        self.assertEqual(rows[1]["history"], [])

    def test_missing_source_is_not_fabricated(self):
        self.targets["units"][0]["sources"] = []
        with self.assertRaisesRegex(ValueError, "Missing source"):
            sync(self.plans, self.targets, self.config)

    def test_duplicate_mapping_is_rejected(self):
        sync(self.plans, self.targets, self.config)
        rows = self.plans["annual_application_calendar"]["companies"]
        rows.append(dict(rows[-1], id="duplicate"))
        with self.assertRaisesRegex(ValueError, "Duplicate calendar mapping"):
            sync(self.plans, self.targets, self.config)


if __name__ == "__main__":
    unittest.main()
