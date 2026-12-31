import copy
import sys
import unittest
from datetime import datetime, timezone
from pathlib import Path
from bs4 import BeautifulSoup
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import discover_career_alumni as m

NOW = datetime(2026, 12, 31, tzinfo=timezone.utc)
GROUP = {"id":"test","name":"测试导师","alumni_url":"https://example.edu.cn/alumni"}
FIELDS = dict(training="博士", year="2024", employer="示例科技有限公司", city="深圳",
              department="研发中心", role="研究员", work_content="DFT催化剂设计",
              employment_type="正式就业", ownership="国有企业", advisor="测试导师")

class AlumniTests(unittest.TestCase):
    def test_verified(self):
        row=m.make_case(FIELDS,GROUP,GROUP["alumni_url"],NOW)
        self.assertEqual(row["tier"],"verified")
        self.assertNotIn("测试导师",str(row))
    def test_lead_missing_duty(self):
        row=m.make_case(dict(FIELDS,work_content=""),GROUP,GROUP["alumni_url"],NOW)
        self.assertEqual(row["tier"],"lead")
    def test_exclusions(self):
        for patch in ({"training":"硕士"},{"year":"2010"},{"city":"深圳（总部）"},
                      {"role":"博士后"},{"work_content":"电催化DFT"},{"city":"北京"},
                      {"employment_type":"博士后"},{"role":"销售经理"}):
            self.assertIsNone(m.make_case(dict(FIELDS,**patch),GROUP,GROUP["alumni_url"],NOW))
    def test_same_row_and_advisor(self):
        headers=["导师","培养类型","毕业年份","就业单位","工作地点","研发部门","岗位","工作内容","就业性质","单位性质"]
        values=[FIELDS[k] for k in ("advisor","training","year","employer","city","department","role","work_content","employment_type","ownership")]
        tr=lambda row: "<tr>"+"".join("<td>"+v+"</td>" for v in row)+"</tr>"
        html="<table>"+tr(headers)+tr(values)+"</table>"
        soup=BeautifulSoup(html,"html.parser")
        self.assertEqual(len(m.extract_tables(soup,GROUP,GROUP["alumni_url"],NOW)),1)
        self.assertEqual(m.extract_tables(soup,dict(GROUP,name="其他导师",alumni_url=""),"https://example.edu.cn/news",NOW),[])
        bad="<table>"+tr(headers)+tr(values[:4])+tr(values[4:])+"</table>"
        self.assertEqual(m.extract_tables(BeautifulSoup(bad,"html.parser"),GROUP,GROUP["alumni_url"],NOW),[])
    def test_dedup_and_archive(self):
        row=m.make_case(FIELDS,GROUP,GROUP["alumni_url"],NOW)
        data={"destinations":[dict(row,tier="archive")]}
        self.assertEqual(m.merge_cases(data,[row]),0)
        self.assertEqual(data["destinations"][0]["tier"],"archive")
        data={"destinations":[]}
        self.assertEqual(m.merge_cases(data,[row,row]),1)
        self.assertEqual(len(data["destinations"]),1)
    def test_link_and_calendar(self):
        row=m.make_case(FIELDS,GROUP,GROUP["alumni_url"],NOW)
        data={"destinations":[row]}
        targets={"units":[]}
        plans={"records":[],"annual_application_calendar":{"companies":[]}}
        config={"employer_groups":[]}
        ids=m.link_targets(data,targets,plans,config)
        self.assertEqual(len(ids),1)
        self.assertEqual(plans["annual_application_calendar"]["companies"][0]["unit_ids"],ids)
        self.assertEqual(plans["annual_application_calendar"]["companies"][0]["history"],[])
        self.assertEqual(m.link_targets(data,targets,plans,config),[])
        self.assertEqual(len(targets["units"]),1)
    def test_no_guessed_ownership(self):
        row=m.make_case(dict(FIELDS,ownership=""),GROUP,GROUP["alumni_url"],NOW)
        self.assertEqual(m.link_targets({"destinations":[row]},{"units":[]},{"records":[]},{}),[])
    def test_url_boundary(self):
        self.assertTrue(m.approved("https://school.edu.cn/path",{"edu.cn"}))
        for url in ("http://school.edu.cn","https://school.edu.cn.evil.test","https://school.edu.cn:1234/x","https://a:b@school.edu.cn/","https://127.0.0.1/"):
            self.assertFalse(m.approved(url,{"edu.cn"}))
if __name__ == "__main__":
    unittest.main()
