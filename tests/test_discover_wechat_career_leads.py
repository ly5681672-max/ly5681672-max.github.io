import importlib.util
import pathlib
import unittest

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "scripts" / "discover_wechat_career_leads.py"
SPEC = importlib.util.spec_from_file_location("wechat_career_discovery", SCRIPT)
mod = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mod)


class WeChatCareerDiscoveryTests(unittest.TestCase):
    def test_only_canonical_wechat_article_urls_are_accepted(self):
        self.assertTrue(mod.is_canonical_wechat_url("https://mp.weixin.qq.com/s/Abc_123"))
        self.assertFalse(mod.is_canonical_wechat_url("https://mp.weixin.qq.com/s?__biz=x"))
        self.assertFalse(mod.is_canonical_wechat_url("https://evil.example/s/Abc_123"))

    def test_official_domain_match_has_host_boundary(self):
        self.assertTrue(mod.host_matches("job.sinopec.com", ["sinopec.com"]))
        self.assertFalse(mod.host_matches("sinopec.com.evil.example", ["sinopec.com"]))

    def test_direct_links_must_be_https_and_allowlisted(self):
        article = {
            "content": (
                "官网 https://job.sinopec.com/recruit/notice?id=1 "
                "转载 https://random.example/jobs/1 "
                "公众号 http://job.sinopec.com/recruit/notice?id=2"
            )
        }
        self.assertEqual(
            mod.direct_official_urls(article, ["sinopec.com"]),
            ["https://job.sinopec.com/recruit/notice?id=1"],
        )

    def test_publication_date_requires_explicit_label(self):
        self.assertEqual(mod.explicit_publication_date("报名截止：2026年12月20日"), "")
        self.assertEqual(mod.explicit_publication_date("发布时间：2026年12月04日"), "2026年12月04日")

    def test_deadline_is_not_confused_with_publication_date(self):
        self.assertEqual(
            mod.extract_deadlines("报名截止时间：2026年12月20日"),
            ["2026-12-20"],
        )

    def test_broad_job_fair_is_not_a_specific_research_lead(self):
        self.assertFalse(
            mod.is_target_recruitment_lead(
                ["深圳", "广州"], ["招聘", "岗位", "研究员"], ["材料", "人工智能"]
            )
        )

    def test_specific_catalysis_or_computational_job_is_a_lead_candidate(self):
        self.assertTrue(
            mod.is_target_recruitment_lead(
                ["深圳"], ["招聘", "助理研究员"], ["计算化学", "第一性原理"]
            )
        )


if __name__ == "__main__":
    unittest.main()
