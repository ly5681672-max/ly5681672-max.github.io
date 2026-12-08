import importlib.util
import json
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

spec = importlib.util.spec_from_file_location("fresh", Path(__file__).resolve().parents[1] / "scripts/check_domain_expert_freshness.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        (self.root / "_data").mkdir()
        self.now = datetime(2026, 12, 8, 1, 0, tzinfo=timezone.utc)

    def write(self, stamp, candidate_stamp=None):
        for name, key, value in [(m.DATA[0], "papers", stamp), (m.DATA[1], "candidates", candidate_stamp or stamp)]:
            (self.root / "_data" / name).write_text(json.dumps({"generated_at": value, key: []}), encoding="utf-8")

    def test_beijing_midnight_and_empty_results_are_valid(self):
        self.write("2026-12-07T16:01:00+00:00")
        self.assertEqual(m.freshness_errors(self.root, self.now), [])

    def test_stale_candidate_and_future_timestamp(self):
        self.write("2026-12-08T02:00:00+00:00", "2026-12-07T15:59:00+00:00")
        self.assertEqual(len(m.freshness_errors(self.root, self.now)), 2)

    def test_missing_and_naive_timestamp(self):
        self.assertEqual(len(m.freshness_errors(self.root, self.now)), 2)
        self.write("2026-12-08T00:00:00")
        self.assertEqual(len(m.freshness_errors(self.root, self.now)), 2)

    def test_isolation(self):
        for name in m.ACADEMIC_CHAIN:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("OpenAlex", encoding="utf-8")
        self.assertEqual(m.isolation_errors(self.root), [])
        (self.root / m.ACADEMIC_CHAIN[0]).write_text("DEEPSEEK_API_KEY", encoding="utf-8")
        self.assertEqual(len(m.isolation_errors(self.root)), 1)
