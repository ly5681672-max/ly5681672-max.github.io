import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from pending_publications import validate, reconcile


def record():
    return {"title": "Synthetic test manuscript", "authors": ["Example Person", "Yaqian Li", "Another Example"],
            "journal": "Test Journal", "status": "under_review", "updated_on": "2026-12-28"}


class PendingPublicationsTests(unittest.TestCase):
    def test_separate_corresponding_author(self):
        validate([dict(record(), separate_corresponding_author="Example Correspondent")])
        for name in ("yaqian li", "Example Person", None, "<script>", "a@b.com", "unknown"):
            with self.assertRaises(ValueError):
                validate([dict(record(), separate_corresponding_author=name)])

    def test_active_statuses(self):
        for status in ['submitted', 'with_editor', 'under_review', 'required_reviews_completed', 'decision_in_process', 'major_revision', 'minor_revision', 'revision_submitted', 'accepted', 'revision']:
            validate([dict(record(), status=status)])
        for status in ("rejected", "published", "unknown"):
            with self.assertRaises(ValueError):
                validate([dict(record(), status=status)])

    def test_empty_and_valid(self):
        self.assertEqual(validate([]), [])
        self.assertEqual(validate([record()]), [record()])

    def test_unknown_extra_fields_fail_closed(self):
        for field in ("email", "manuscript_id", "review_comment", "attachment", "message_id"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate([dict(record(), **{field: "private"})])

    def test_missing_self_or_partial_authors(self):
        for authors in (["Y. Li"], ["Yaqian Li", "et al."], ["Yaqian Li", "Yaqian Li"]):
            with self.subTest(authors=authors), self.assertRaises(ValueError):
                validate([dict(record(), authors=authors)])

    def test_reject_bad_date_status_and_email(self):
        for item in (dict(record(), updated_on="unknown"), dict(record(), status="published"),
                     dict(record(), journal="person@example.com"), dict(record(), title="<script>")):
            with self.subTest(item=item), self.assertRaises(ValueError):
                validate([item])

    def test_duplicate_same_title_across_journals(self):
        with self.assertRaises(ValueError):
            validate([record(), dict(record(), title="SYNTHETIC  TEST MANUSCRIPT", journal="Second Journal")])

    def test_published_exact_match_only(self):
        bib = """@article{test,
 title = {Synthetic test manuscript},
 journal = {Test Journal},
 author = {Person, Example and Li, Yaqian},
 doi = {10.1234/example},
}
"""
        self.assertEqual(reconcile([record()], bib), [])
        self.assertEqual(reconcile([record()], bib.replace("Test Journal", "Another Journal")), [record()])
        self.assertEqual(reconcile([record()], bib.replace("Li, Yaqian", "Li, Other")), [record()])
        self.assertEqual(reconcile([record()], bib.replace("10.1234/example", "none")), [record()])
        self.assertEqual(reconcile([record()], bib.replace("Synthetic test manuscript", "Synthetic test manuscript plus")), [record()])


if __name__ == "__main__":
    unittest.main()
