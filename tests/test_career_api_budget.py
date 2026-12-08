import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest.mock import Mock
import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from career_api_budget import Budget, BudgetBlocked, reserve_state, DAILY_HARD, MONTHLY_HARD

def empty():
    return {"schema": 1, "days": {}, "months": {}, "blocked": None}

class Ledger:
    def __init__(self):
        self.state = empty()
        self.writes = 0
    def read(self):
        import copy
        return str(self.writes), copy.deepcopy(self.state)
    def write(self, parent, state):
        if parent != str(self.writes):
            raise BudgetBlocked("race")
        self.state = state
        self.writes += 1

class Tests(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 12, 8, 10, tzinfo=timezone(timedelta(hours=8)))
    def test_daily_hard_shared_by_runs(self):
        state = empty()
        for _ in range(160):
            reserve_state(state, "search", self.now, "deep")
        for _ in range(90):
            reserve_state(state, "fetch", self.now, "deep")
        self.assertEqual(sum(state["days"]["2026-12-08"].values()), DAILY_HARD)
        with self.assertRaises(BudgetBlocked):
            reserve_state(state, "search", self.now, "deep")
    def test_monthly_hard_and_new_day(self):
        state = empty()
        state["months"]["2026-12"] = MONTHLY_HARD
        with self.assertRaises(BudgetBlocked):
            reserve_state(state, "fetch", self.now)
        reserve_state(state, "fetch", self.now.replace(month=1, year=2027))
    def test_default_daily_and_monday(self):
        state = empty()
        for _ in range(8):
            reserve_state(state, "search", self.now)
        with self.assertRaises(BudgetBlocked):
            reserve_state(state, "search", self.now)
        monday = self.now - timedelta(days=1)
        for _ in range(20):
            reserve_state(state, "search", monday)
        with self.assertRaises(BudgetBlocked):
            reserve_state(state, "search", monday)
    def test_provider_error_blocks_next_run_and_counts_attempt(self):
        ledger = Ledger()
        budget = Budget(ledger=ledger, now=lambda: self.now)
        sender = Mock()
        sender.return_value.status_code = 402
        with self.assertRaises(requests.HTTPError):
            budget.request(sender, "search", "https://example.invalid")
        other = Budget(ledger=ledger, now=lambda: self.now)
        with self.assertRaises(BudgetBlocked):
            other.request(sender, "fetch", "https://example.invalid")
        self.assertEqual(sender.call_count, 1)
        self.assertEqual(ledger.state["days"]["2026-12-08"]["search"], 1)
    def test_ledger_failure_prevents_network(self):
        ledger = Ledger()
        ledger.write = Mock(side_effect=BudgetBlocked("write failed"))
        sender = Mock()
        with self.assertRaises(BudgetBlocked):
            Budget(ledger=ledger, now=lambda: self.now).request(sender, "search", "https://example.invalid")
        sender.assert_not_called()
    def test_failed_network_counts_and_retry_cannot_bypass(self):
        ledger = Ledger()
        sender = Mock(side_effect=requests.ConnectionError("offline"))
        budget = Budget(ledger=ledger, now=lambda: self.now)
        for _ in range(8):
            with self.assertRaises(requests.ConnectionError):
                budget.request(sender, "search", "https://example.invalid")
        with self.assertRaises(BudgetBlocked):
            budget.request(sender, "search", "https://example.invalid")
        self.assertEqual(sender.call_count, 8)

if __name__ == "__main__":
    unittest.main()
