import unittest
from datetime import datetime, timezone
from scripts.update_career_notifications import update

NOW = datetime(2026, 12, 3, 3, tzinfo=timezone.utc)


def row(kind="role", values=None, deadline="", state=""):
    return {"kind": kind, "title": "测试", "anchor": "position-test", "fallback": "career-soe",
            "values": values or ["unchanged"], "source_state": state, "deadline": deadline}


def baseline(rows):
    return {"schema": 1, "baseline_at": "2026-12-02", "snapshot": rows, "events": []}


class CareerNotificationsTest(unittest.TestCase):
    def test_no_change_no_notification(self):
        current = {"role:a": row()}
        self.assertEqual(update(baseline(current), current, NOW)["events"], [])

    def test_new_role_not_claimed_as_open(self):
        result = update(baseline({}), {"role:a": row()}, NOW)
        self.assertEqual(len(result["events"]), 1)
        self.assertIn("非已核验在招", result["events"][0]["detail"])
        self.assertEqual(update(result, result["snapshot"], NOW)["events"], result["events"])

    def test_deadline_once_and_lost_verification(self):
        current = {"active:a": row("active", deadline="2026-12-05")}
        result = update(baseline(current), current, NOW)
        self.assertEqual([event["kind"] for event in result["events"]], ["deadline"])
        self.assertEqual(update(result, current, NOW)["events"], result["events"])
        removed = update(result, {}, NOW)
        self.assertTrue(any(event["kind"] == "removed" and "不推定招聘取消" in event["detail"] for event in removed["events"]))

    def test_content_and_source_state_changes(self):
        old = {"role:a": row(state="SOURCE_VISIBLE")}
        new = {"role:a": row(values=["changed"], state="SOURCE_UNREADABLE")}
        result = update(baseline(old), new, NOW)
        self.assertEqual({event["kind"] for event in result["events"]}, {"change", "source"})
        self.assertEqual(update(result, new, NOW)["events"], result["events"])

    def test_policy_and_weekly_events_are_not_vacancies(self):
        from scripts.update_career_notifications import make_snapshot
        config = {"selection_standard": {"title": "七项标准", "version": "v1", "sections": []}}
        weekly = {"reviewed_on": "2026-12-03", "summary": "完成复评", "new_leads": "无", "reclassified": "无", "unresolved": "名额"}
        current = make_snapshot({}, {"weekly_review": weekly}, {}, config)
        result = update(baseline({}), current, NOW)
        self.assertEqual({event["label"] for event in result["events"]}, {"最高筛选标准已确认", "周度深度调研已记录"})
        self.assertEqual(update(result, current, NOW)["events"], result["events"])
        self.assertNotIn("weekly:latest", make_snapshot({}, {"weekly_review": {"reviewed_on": "2026-12-03"}}, {}, config))

    def test_first_active_announcement_and_deadline(self):
        current = {"active:a": row("active", deadline="2026-12-04")}
        result = update(baseline({}), current, NOW)
        self.assertEqual({event["kind"] for event in result["events"]}, {"new", "deadline"})
        self.assertEqual(len({event["id"] for event in result["events"]}), 2)


if __name__ == "__main__":
    unittest.main()
