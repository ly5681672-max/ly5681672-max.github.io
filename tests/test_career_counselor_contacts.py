import json
import re
import unittest
from pathlib import Path


class CounselorContactTests(unittest.TestCase):
    def test_active_counselor_contacts_are_structured(self):
        data = json.loads(Path("_data/career_counselor_jobs.json").read_text(encoding="utf-8"))
        for job in data["jobs"]:
            if job["status"] not in {"OPEN_UNTIL_FILLED", "DEADLINE_UNCONFIRMED"}:
                continue
            with self.subTest(job=job["id"]):
                email = job.get("application_email", "")
                self.assertRegex(email, r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$")
                self.assertTrue(job.get("email_subject", "").strip())
                self.assertTrue(job.get("application_instruction", "").strip())
                self.assertNotIn("@", job.get("application_method", ""))


if __name__ == "__main__":
    unittest.main()
