import unittest
from datetime import date
from scripts.crawl_career_opportunities import candidate_links, summarize_evidence, seed_urls

TODAY = date(2026, 12, 3)

class DiscoveryTests(unittest.TestCase):
    def test_old_closed_and_sales_excluded_before_fetch(self):
        base = "https://example.org/recruit/"
        row = {"url": base, "internal_links": [
            {"href": "/xwzx/201012/t20101222_262416.html", "text": "博士后招聘"},
            {"href": "/closed", "text": "计算催化博士后招聘（已结束）"},
            {"href": "/manager", "text": "华南区业务经理招聘"},
            {"href": "/fresh", "text": "人工智能赋能多相催化博士后招聘"},
            {"href": "/generic", "text": "招聘信息"},
            {"href": "/unknown", "text": ""},
        ]}
        self.assertEqual(candidate_links(row, TODAY), ["https://example.org/fresh", "https://example.org/generic"])

    def test_markdown_label_and_visible_date(self):
        row = {"url": "https://example.org/recruit/", "markdown":
            "[计算催化博士后招聘](https://example.org/old) 2023-05-01\n"
            "[AI4S博士后招聘](https://example.org/new) 2026-11-10"}
        self.assertEqual(candidate_links(row, TODAY), ["https://example.org/new"])

    def test_positive_control_not_recommendation(self):
        row = summarize_evidence({"success": True, "kind": "positive_control", "markdown":
            "博士后招聘\n分子筛多相催化反应数据库\nAI4S催化剂设计"})
        self.assertTrue(row["benchmark_recovered"])
        self.assertFalse(row["professional_fit_verified"])

    def test_manager_not_candidate(self):
        row = summarize_evidence({"success": True, "kind": "regional_role", "markdown": "华南区业务经理招聘"})
        self.assertEqual(row["review_state"], "NO_ROLE_EVIDENCE")
        self.assertFalse(row["professional_fit_verified"])

    def test_research_candidate_requires_review(self):
        row = summarize_evidence({"success": True, "kind": "regional_role", "markdown": "博士后招聘\n计算催化与反应动力学"})
        self.assertEqual(row["review_state"], "CANDIDATE_NEEDS_ROLE_REVIEW")
        self.assertFalse(row["professional_fit_verified"])

    def test_registered_sources_deduplicated(self):
        config = {"crawl_discovery_sources": [
            {"unit": "benchmark", "url": "https://example.org/post", "kind": "positive_control"},
            {"unit": "duplicate", "url": "https://example.org/post", "kind": "regional_role"}]}
        self.assertEqual(len(seed_urls({"units": []}, config, {})), 1)

if __name__ == "__main__":
    unittest.main()
