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

    def test_article_employer_matches_curated_legal_entity_alias(self):
        config = {
            "official_domains": ["regcc.cn", "szbl.ac.cn"],
            "employer_groups": [{
                "id": "soe",
                "title": "每日央国企岗位动态",
                "domains": ["regcc.cn"],
                "companies": [{
                    "name": "中稀（深圳）研究院有限公司（中国稀土集团所属）",
                    "domains": ["regcc.cn"],
                }],
            }],
        }
        article = {
            "title": "中稀研究院全球诚聘科技创新领军人才",
            "content": "用人单位：中稀（深圳）研究院有限公司，工作地点深圳。",
        }
        matches = mod.article_expected_employers(article, config)
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["name"], "中稀（深圳）研究院有限公司")
        self.assertEqual(matches[0]["domains"], ["regcc.cn"])
        short_article = {
            "title": "中稀研究院全球诚聘科技创新领军人才",
            "content": "中稀研究院招聘科技创新人才，工作地点深圳。",
        }
        short_matches = mod.article_expected_employers(short_article, config)
        self.assertEqual(len(short_matches), 1)
        self.assertEqual(short_matches[0]["domains"], ["regcc.cn"])

    def test_unmatched_article_does_not_infer_an_employer(self):
        config = {
            "official_domains": ["regcc.cn"],
            "employer_groups": [{
                "id": "soe", "title": "每日央国企岗位动态",
                "domains": ["regcc.cn"], "companies": [],
            }],
        }
        article = {"title": "博士研发招聘", "content": "广州某研究院招聘博士。"}
        self.assertEqual(mod.article_expected_employers(article, config), [])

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
                ["深圳", "广州"], ["招聘", "岗位", "研究员"], []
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
