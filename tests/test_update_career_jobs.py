import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts/update_career_jobs.py"
SPEC = importlib.util.spec_from_file_location("career_jobs", SCRIPT)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class CareerJobDiscoveryTests(unittest.TestCase):
    def setUp(self):
        self.config = {
            "official_domains": ["zhaopin.csg.cn", "csg.cn", "job.sinopec.com"],
            "discovery_domains": ["iguopin.com"],
            "industry_terms": {
                "能源电力与虚拟电厂": ["电力", "能源", "虚拟电厂"],
                "石油化工与催化材料": ["催化", "化工", "石化"],
                "人工智能与科研数字化": ["人工智能", "机器学习", "算法"],
            },
            "role_terms": ["招聘", "博士", "岗位", "研究员"],
            "guangzhou_terms": ["广州", "广州市", "黄埔区"],
            "lookback_days": 45,
        }

    def test_official_domain_exact_and_subdomain(self):
        self.assertTrue(mod.host_matches("zhaopin.csg.cn", self.config["official_domains"]))
        self.assertTrue(mod.host_matches("sub.zhaopin.csg.cn", self.config["official_domains"]))
        self.assertFalse(mod.host_matches("fakecsg.cn.evil.com", self.config["official_domains"]))

    def test_industry_classification(self):
        tags = mod.classify("广州研究院招聘博士：虚拟电厂与人工智能技术研究", self.config)
        self.assertIn("能源电力与虚拟电厂", tags)
        self.assertIn("人工智能与科研数字化", tags)

    def test_requires_explicit_guangzhou_evidence(self):
        self.assertTrue(mod.has_guangzhou_evidence("工作地点：广州市黄埔区", self.config))
        self.assertFalse(mod.has_guangzhou_evidence("工作地点：深圳市", self.config))

    def test_requires_recruitment_signal(self):
        self.assertTrue(mod.is_role_notice("博士后招聘公告", self.config))
        self.assertFalse(mod.is_role_notice("企业年度经营分析报告", self.config))

    def test_match_score_prioritizes_phd_research_guangzhou(self):
        score = mod.relevance_score("广州研究院博士招聘", ["能源电力与虚拟电厂"])
        self.assertGreaterEqual(score, 12)

    def test_html_cleanup(self):
        self.assertEqual(mod.strip_html("<b>广州</b> 博士招聘"), "广州 博士招聘")


if __name__ == "__main__":
    unittest.main()
