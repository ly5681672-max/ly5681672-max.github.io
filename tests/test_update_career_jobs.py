import importlib.util
import pathlib
import json
import unittest
from datetime import datetime, timezone
from unittest.mock import patch
from urllib.error import HTTPError
import xml.etree.ElementTree as ET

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

    def test_requires_target_city_evidence(self):
        self.assertTrue(mod.has_target_city_evidence("工作地点：广州市黄埔区", self.config))
        self.assertTrue(mod.has_target_city_evidence("工作地点：深圳市", self.config))
        for city in ("佛山", "东莞", "惠州", "中山市", "珠海"):
            self.assertTrue(mod.has_target_city_evidence("工作地点：" + city, self.config))
        self.assertFalse(mod.has_target_city_evidence("工作地点：北京市", self.config))

    def test_requires_recruitment_signal(self):
        self.assertTrue(mod.is_role_notice("博士后招聘公告", self.config))
        self.assertFalse(mod.is_role_notice("企业年度经营分析报告", self.config))

    def test_match_score_prioritizes_phd_research_guangzhou(self):
        score = mod.relevance_score("广州研究院博士招聘", ["工业催化与催化剂研发"])
        self.assertGreaterEqual(score, 12)

    def test_html_cleanup(self):
        self.assertEqual(mod.strip_html("<b>广州</b> 博士招聘"), "广州 博士招聘")


    def test_candidate_admission_and_rejection(self):
        now = datetime(2026, 12, 3, tzinfo=timezone.utc)
        def item(title):
            node = ET.Element("item")
            ET.SubElement(node, "title").text = title
            ET.SubElement(node, "link").text = "https://job.sinopec.com/example-test-only"
            ET.SubElement(node, "source", {"url": "https://job.sinopec.com/"}).text = "测试来源"
            ET.SubElement(node, "pubDate").text = "Wed, 02 Dec 2026 00:00:00 GMT"
            return node
        with patch.object(mod, "resolve_allowed_url", return_value="https://job.sinopec.com/example-test-only"):
            result = mod.item_to_record(item("广州研究院招聘博士：催化剂研发与DFT"), "广州", self.config, now)
            self.assertIsNotNone(result)
            self.assertEqual(result["status"], "PROVISIONAL")
            self.assertIsNotNone(mod.item_to_record(item("深圳催化剂研发博士招聘"), "深圳", self.config, now))
            self.assertIsNone(mod.item_to_record(item("北京催化剂研发博士招聘"), "深圳", self.config, now))
            self.assertIsNone(mod.item_to_record(item("广州虚拟电厂人工智能岗位招聘"), "广州", self.config, now))
            self.assertIsNone(mod.item_to_record(item("广州通用大模型算法招聘"), "广州", self.config, now))

    def test_retry_transient_http_error(self):
        from unittest.mock import MagicMock
        response = MagicMock()
        response.__enter__.return_value.read.return_value = b"<rss/>"
        error = HTTPError("https://news.google.com/", 503, "temporary", {}, None)
        with patch.object(mod, "urlopen", side_effect=[error, response]) as request, patch.object(mod.time, "sleep"):
            self.assertEqual(mod.fetch_feed("广州 化工", "google"), b"<rss/>")
            self.assertEqual(request.call_count, 2)


    def test_campus_and_history_labels(self):
        now = datetime(2026, 12, 3, tzinfo=timezone.utc)
        recent = {"publication_date": "2026-11-20"}
        old = {"publication_date": "2026-03-10"}
        text = "广州化工研究院2027届校园招聘博士"
        current = mod.annotate_recruitment(dict(recent), text, self.config, now)
        self.assertEqual(current["display_group"], "campus")
        self.assertTrue(current["campus_priority"])
        history = mod.annotate_recruitment(dict(old), text, self.config, now)
        self.assertEqual(history["display_group"], "archive")
        self.assertEqual(history["application_deadline"], "")
        self.assertEqual(mod.annotate_recruitment(dict(recent), text + " 报名截止日期：2026年11月30日", self.config, now)["display_group"], "archive")
        future = mod.annotate_recruitment(dict(old), text + " 报名截止日期：2026年12月31日", self.config, now)
        self.assertEqual(future["display_group"], "campus")
        self.assertEqual(future["application_deadline"], "2026-12-31")
        self.assertEqual(mod.annotate_recruitment(dict(recent), "广州化工博士后招聘", self.config, now)["recruitment_type"], "博士后招聘")

    def test_one_year_admission_and_campus_search(self):
        now = datetime(2026, 12, 3, tzinfo=timezone.utc)
        def item(date):
            node = ET.Element("item")
            ET.SubElement(node, "title").text = "广州研究院校园招聘：化工博士"
            ET.SubElement(node, "link").text = "https://job.sinopec.com/example-test-only"
            ET.SubElement(node, "source", {"url": "https://job.sinopec.com/"}).text = "测试来源"
            ET.SubElement(node, "pubDate").text = date
            return node
        self.assertEqual(self.config["lookback_days"], 365)
        with patch.object(mod, "resolve_allowed_url", return_value="https://job.sinopec.com/example-test-only"):
            older = mod.item_to_record(item("Tue, 03 Mar 2026 00:00:00 GMT"), "广州 校招", self.config, now)
            self.assertIsNotNone(older)
            self.assertEqual(older["display_group"], "archive")
            self.assertIsNone(mod.item_to_record(item("Mon, 01 Dec 2025 00:00:00 GMT"), "广州 校招", self.config, now))
        with patch.object(mod, "fetch_feed", return_value=b"<rss><channel/></rss>") as fetch, patch.object(mod.OUTPUT.__class__, "exists", return_value=False):
            data, report = mod.gather(self.config, now)
            queries = [call.args[0] for call in fetch.call_args_list]
            self.assertTrue(all("when:365d" in q for q in queries))
            self.assertTrue(any("校园招聘" in q for q in queries))
            self.assertEqual(report["queries_succeeded"], len(queries))
            self.assertEqual(data["jobs"], [])


    def test_active_notice_requires_original_official_application_period(self):
        now = datetime(2026, 12, 3, tzinfo=timezone.utc)
        title = "广州化工研究院博士校园招聘"
        url = "https://job.sinopec.com/example-test-only"
        record = {"title": title, "official_notice_url": url,
                  "publication_date": "2026-03-01"}
        with patch.object(mod, "fetch_official_notice", return_value=(url, title, title + " 报名时间：2026年11月1日至2026年12月31日")):
            verified, reason = mod.verify_active_notice(record, self.config, now)
            self.assertEqual(reason, "announced_open")
            self.assertEqual(verified["recruitment_status"], "ANNOUNCED_OPEN")
            self.assertEqual(verified["display_group"], "campus")
            self.assertEqual(verified["application_deadline"], "2026-12-31")
        for body in (
            title,
            title + " 报名截止日期：2026年12月31日",
            title + " 报名时间：2026年3月1日至2026年4月30日",
            title + " 报名时间：2026年12月10日至2026年12月31日",
            title + " 报名时间：2026年11月1日至2026年12月3日",
            title + " 报名时间：2026年11月1日至2026年12月31日 报名已结束",
        ):
            with patch.object(mod, "fetch_official_notice", return_value=(url, title, body)):
                self.assertIsNone(mod.verify_active_notice(record, self.config, now)[0])
        with patch.object(mod, "fetch_official_notice", side_effect=OSError("unreachable")):
            self.assertIsNone(mod.verify_active_notice(record, self.config, now)[0])
        with patch.object(mod, "fetch_official_notice", return_value=(url, "招聘首页", title + " 报名时间：2026年11月1日至2026年12月31日")):
            self.assertIsNone(mod.verify_active_notice(record, self.config, now)[0])
        self.assertIsNone(mod.verify_active_notice(dict(record, official_notice_url=""), self.config, now)[0])


    def test_employer_classification_uses_official_domain(self):
        self.assertEqual(mod.identify_employer("https://job.sinopec.com/notice", self.config)["employer_group"], "soe")
        self.assertEqual(mod.identify_employer("https://careers.evonik.com/job", self.config)["employer_group"], "foreign")
        self.assertEqual(mod.identify_employer("https://tinci.com/notice", self.config)["employer_group"], "listed")
        self.assertEqual(mod.identify_employer("https://tinci.com/notice", self.config)["stock_code"], "002709")
        self.assertIsNone(mod.identify_employer("https://tinci.com.evil.com/notice", self.config))
        self.assertIsNone(mod.identify_employer("https://www.gz.gov.cn/notice", self.config))
        self.assertIsNone(mod.identify_employer("https://www.iguopin.com/notice", self.config))

    def test_foreign_and_listed_share_active_notice_gate(self):
        now = datetime(2026, 12, 3, tzinfo=timezone.utc)
        for url, title, body, group in (
            ("https://basf.jobs/example-test-only", "Guangzhou catalyst research engineer", "Guangzhou catalyst research engineer graduate programme Application period: 2026-11-01 to 2026-12-31", "foreign"),
            ("https://tinci.com/example-test-only", "广州化工博士校园招聘", "广州化工博士校园招聘 报名时间：2026年11月1日至2026年12月31日", "listed"),
        ):
            record = {"title": title, "official_notice_url": url, "publication_date": "2026-11-01"}
            with patch.object(mod, "fetch_official_notice", return_value=(url, title, body)):
                result, reason = mod.verify_active_notice(record, self.config, now)
                self.assertEqual(reason, "announced_open")
                self.assertEqual(result["employer_group"], group)
                self.assertTrue(result["campus_priority"])
            with patch.object(mod, "fetch_official_notice", return_value=(url, title, body + " Applications closed 报名已截止")):
                self.assertIsNone(mod.verify_active_notice(record, self.config, now)[0])

    def test_employer_groups_are_configured_for_daily_search(self):
        groups = self.config["employer_groups"]
        self.assertEqual([group["id"] for group in groups], ["soe", "foreign", "listed", "research"])
        queries = " ".join(self.config["queries"] + self.config["campus_queries"])
        for group in groups[1:3]:
            for company in group["companies"]:
                self.assertTrue(any(domain in queries for domain in company["domains"]))
                self.assertTrue(company["evidence"].startswith("https://"))
        research = groups[3]
        self.assertEqual(research["companies"][0]["name"], "深圳湾实验室")
        self.assertIn("szbl.ac.cn", research["companies"][0]["domains"])
        self.assertTrue(research["companies"][0]["careers"].startswith("https://"))


    def test_recruitment_plan_registry_and_daily_channel_check(self):
        plans = json.loads(mod.PLAN_DATA.read_text(encoding="utf-8"))
        self.assertEqual({p["group"] for p in plans["records"]}, {"soe", "foreign", "listed"})
        self.assertEqual(len({p["id"] for p in plans["records"]}), len(plans["records"]))
        self.assertTrue(all(p["evidence_url"].startswith("https://") for p in plans["records"]))
        now = datetime(2026, 12, 3, tzinfo=timezone.utc)
        sample = {"records": [
            {"id": "plan-a", "monitor_url": "https://example.org/careers", "markers": ["campus"]},
            {"id": "plan-b", "monitor_url": "https://example.org/careers", "markers": ["campus"]},
            {"id": "plan-c", "monitor_url": "https://example.org/other", "markers": ["unknown"]},
            {"id": "plan-d", "monitor_url": "https://example.org/error", "markers": ["campus"]},
        ]}
        with patch.object(mod, "fetch_official_notice", side_effect=[
            ("https://example.org/careers", "Campus", "Recruitment program"),
            ("https://example.org/other", "Careers", "No marker"),
            OSError("network failure"),
        ]) as fetch:
            checks = mod.check_plan_channels(sample, now)
            self.assertEqual(fetch.call_count, 3)
            self.assertEqual(checks["plan-a"]["state"], "SOURCE_VISIBLE")
            self.assertEqual(checks["plan-b"]["state"], "SOURCE_VISIBLE")
            self.assertEqual(checks["plan-c"]["state"], "MANUAL_REVIEW_REQUIRED")
            self.assertEqual(checks["plan-d"]["state"], "SOURCE_UNREADABLE")
            self.assertNotIn("recruitment_status", checks["plan-a"])


    def test_verified_public_wechat_sources_and_link_discovery(self):
        from unittest.mock import MagicMock
        plans = json.loads(mod.PLAN_DATA.read_text(encoding="utf-8"))
        channels = plans["public_source_channels"]
        self.assertEqual({x["group"] for x in channels}, {"soe", "foreign", "listed"})
        self.assertTrue(all("site:mp.weixin.qq.com" in x["query"] for x in channels))
        self.assertNotIn("mp.weixin.qq.com", self.config["official_domains"])
        channel = next(x for x in channels if x.get("discover_wechat"))
        response = MagicMock()
        response.__enter__.return_value = response
        response.geturl.return_value = channel["url"]
        response.headers.get_content_type.return_value = "text/html"
        response.headers.get_content_charset.return_value = "utf-8"
        response.read.return_value = (
            '<a href="https://mp.weixin.qq.com/s/test-only">2027届校园招聘</a>'
            '<a href="https://mp.weixin.qq.com/s/news">企业新闻</a>'
            '<a href="https://mp.weixin.qq.com.evil.com/s/test">招聘</a>'
            '<a href="https://mp.weixin.qq.com/s/test-only">2027届校园招聘</a>'
        ).encode("utf-8")
        with patch.object(mod, "urlopen", return_value=response):
            links = mod.discover_wechat_articles(channel)
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0]["status"], "UNVERIFIED_ACTIVE")
        self.assertEqual(links[0]["source_url"], channel["url"])
        self.assertNotIn("recruitment_status", links[0])


    def test_postdoc_dedicated_routing_and_safety(self):
        now = datetime(2026, 12, 3, tzinfo=timezone.utc)
        title = "广州计算催化博士后招聘"
        body = title + " 应届毕业生可申请 报名时间：2026年11月1日至2026年12月31日"
        for url in ("https://ce.sysu.edu.cn/test-only", "https://job.sinopec.com/test-only"):
            record = {"title": title, "official_notice_url": url, "publication_date": "2026-11-01"}
            with patch.object(mod, "fetch_official_notice", return_value=(url, title, body)):
                result, reason = mod.verify_active_notice(record, self.config, now)
                self.assertEqual(reason, "announced_open")
                self.assertEqual(result["display_group"], "postdoc")
                self.assertFalse(result["campus_priority"])
            with patch.object(mod, "fetch_official_notice", return_value=(url, title, body + " 报名已截止")):
                self.assertIsNone(mod.verify_active_notice(record, self.config, now)[0])
        url = "https://ce.sysu.edu.cn/test-only"
        title = "广州计算催化博士后招聘"
        record = {"title": title, "official_notice_url": url}
        with patch.object(mod, "fetch_official_notice", return_value=(url, title, title + " 长期招聘")):
            self.assertIsNone(mod.verify_active_notice(record, self.config, now)[0])

    def test_postdoc_source_queries(self):
        self.assertTrue(self.config["postdoc_sources"])
        now = datetime(2026, 12, 3, tzinfo=timezone.utc)
        with patch.object(mod, "fetch_feed", return_value=b"<rss><channel/></rss>") as fetch, patch.object(mod.OUTPUT.__class__, "exists", return_value=False):
            data, report = mod.gather(self.config, now)
        queries = [call.args[0] for call in fetch.call_args_list]
        for query in self.config["postdoc_queries"]:
            self.assertIn(query + " when:365d", queries)
        self.assertEqual(data["postdoc_count"], 0)


    def test_reaction_catalysis_priority_over_generic_materials(self):
        for title in ("广州烯烃环氧化催化剂研发博士", "广州HPPO研发", "Guangzhou epoxidation researcher", "广州钛硅分子筛研发"):
            self.assertTrue(mod.classify(title, self.config), title)
            self.assertEqual(mod.research_priority(title, self.config), 4, title)
        for title in ("广州醇类氧化博士", "广州甘油氧化博士后", "广州选择性氧化研究员"):
            self.assertEqual(mod.research_priority(title, self.config), 3, title)
        for title in ("广州DFT计算催化研发", "广州微观动力学博士后", "广州反应工程研发", "广州加氢催化剂研发"):
            self.assertEqual(mod.research_priority(title, self.config), 2, title)
        for title in ("广州高分子材料研发博士", "广州电池材料测试", "广州功能材料性能检测", "广州电解水析氢研发博士", "广州CO2电还原博士后"):
            self.assertEqual(mod.research_priority(title, self.config), 1, title)

    def test_priority_is_recomputed_from_official_notice(self):
        now = datetime(2026, 12, 3, tzinfo=timezone.utc)
        url = "https://job.sinopec.com/test-only"
        title = "广州化工研究院博士校园招聘"
        record = {"title": title, "official_notice_url": url,
                  "research_priority": 1, "publication_date": "2026-11-01"}
        body = title + " 烯烃环氧化催化剂研发 报名时间：2026年11月1日至2026年12月31日"
        with patch.object(mod, "fetch_official_notice", return_value=(url, title, body)):
            result, reason = mod.verify_active_notice(record, self.config, now)
            self.assertEqual(reason, "announced_open")
            self.assertEqual(result["research_priority"], 4)
            self.assertTrue(result["campus_priority"])
            self.assertEqual(result["recruitment_status"], "ANNOUNCED_OPEN")


    def test_ai_catalysis_discovery_not_generic_ai(self):
        for title in ("广州AI for Catalysis研发博士招聘", "广州催化剂智能建模研发", "广州AI催化研发工程师"):
            self.assertIn("计算催化与AI辅助化工研发", mod.classify(title, self.config))
            self.assertEqual(mod.research_priority(title, self.config), 2)
        self.assertEqual(mod.classify("广州通用人工智能算法工程师招聘", self.config), [])
        self.assertEqual(mod.research_priority("广州烯烃环氧化AI催化剂设计", self.config), 4)


    def test_electrocatalysis_excluded_even_with_ai_or_dft(self):
        for title in ("广州电催化醇氧化博士后", "广州AI电催化剂筛选研发", "广州电化学催化 VASP DFT招聘", "Guangzhou electrocatalysis research scientist", "广州电解水析氢研发", "广州电还原催化剂研究"):
            self.assertEqual(mod.classify(title, self.config), [], title)
        for title in ("广州热催化烯烃环氧化研发", "广州热催化加氢博士后", "广州热催化CO2转化", "Guangzhou thermocatalysis DFT research", "广州VASP分子动力学计算工程师"):
            self.assertTrue(mod.classify(title, self.config), title)
        now = datetime(2026, 12, 3, tzinfo=timezone.utc)
        url = "https://job.sinopec.com/test-only"
        title = "广州化工研究院博士校园招聘"
        record = {"title": title, "official_notice_url": url}
        body = title + " 电催化醇类氧化 DFT AI 报名时间：2026年11月1日至2026年12月31日"
        with patch.object(mod, "fetch_official_notice", return_value=(url, title, body)):
            self.assertIsNone(mod.verify_active_notice(record, self.config, now)[0])


if __name__ == "__main__":
    unittest.main()
