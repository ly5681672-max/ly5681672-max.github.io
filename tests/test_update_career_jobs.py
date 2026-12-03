import importlib.util
import pathlib
import json
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts/update_career_jobs.py"
SPEC = importlib.util.spec_from_file_location("career_jobs", SCRIPT)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class CareerJobDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(mod.CONFIG.read_text(encoding="utf-8"))

    def test_official_domain_exact_and_subdomain(self):
        self.assertTrue(mod.host_matches("job.sinopec.com", self.config["official_domains"]))
        self.assertTrue(mod.host_matches("gdgd.sinopec.com", self.config["official_domains"]))
        self.assertFalse(mod.host_matches("sinopec.com.evil.com", self.config["official_domains"]))

    def test_industry_classification(self):
        tags = mod.classify("广州研究院招聘博士：催化剂设计、DFT与机器学习", self.config)
        self.assertIn("工业催化与催化剂研发", tags)
        self.assertIn("计算催化与AI辅助化工研发", tags)

    def test_reject_unrelated_electricity_and_generic_ai(self):
        for text in ("广州虚拟电厂研发博士", "广州电网人工智能算法研究员", "广州大模型算法工程师"):
            self.assertEqual(mod.classify(text, self.config), [])

    def test_allow_chemical_process_and_materials(self):
        self.assertTrue(mod.classify("广州炼化工艺开发博士", self.config))
        self.assertTrue(mod.classify("广州化工新材料研发", self.config))

    def test_requires_explicit_guangzhou_evidence(self):
        self.assertTrue(mod.has_guangzhou_evidence("工作地点：广州市黄埔区", self.config))
        self.assertFalse(mod.has_guangzhou_evidence("工作地点：深圳市", self.config))

    def test_requires_recruitment_signal(self):
        self.assertTrue(mod.is_role_notice("博士后招聘公告", self.config))
        self.assertFalse(mod.is_role_notice("企业年度经营分析报告", self.config))

    def test_match_score_prioritizes_phd_research_guangzhou(self):
        score = mod.relevance_score("广州研究院博士招聘", ["工业催化与催化剂研发"])
        self.assertGreaterEqual(score, 12)

    def test_html_cleanup(self):
        self.assertEqual(mod.strip_html("<b>广州</b> 博士招聘"), "广州 博士招聘")


if __name__ == "__main__":
    unittest.main()
