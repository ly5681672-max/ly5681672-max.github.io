import importlib.util
import unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('live_check',Path(__file__).resolve().parents[1]/'scripts/check_live_domain_experts.py')
m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
E=[{'id':'lin_dong','name':'Dong Lin（林栋）'}]
C=[{'expert_id':'lin_dong','title':'Paper title','doi':'10.1000/abc','doi_url':'https://doi.org/10.1000/abc'}]
P='<section id="timeline-lin_dong"><h3>Dong Lin（林栋）</h3><a href="https://doi.org/10.1000/abc">Paper title</a></section><a href="https://doi.org/10.1000/abc">Paper title</a>'
class AcceptanceTests(unittest.TestCase):
    def test_valid(self): self.assertEqual(m.verify(P,E,C,[]),[])
    def test_missing_timeline(self): self.assertTrue(m.verify('<p>empty</p>',E,C,[]))
    def test_missing_paper(self): self.assertTrue(m.verify('<section id="timeline-lin_dong">Dong Lin（林栋）</section>',E,C,[]))
    def test_wrong_identity(self): self.assertTrue(m.verify(P.replace('Dong Lin（林栋）','Other'),E,C,[]))

    def test_missing_public_short_button(self):
        experts=[{'id':'lin_dong','name':'Dong Lin（林栋）','preferred_address':{'label':'林教授'}}]
        self.assertTrue(any('short pronunciation button' in x for x in m.verify(P,experts,C,[])))

    def test_deployed_dataset_freshness(self):
        updates = {"generated_at": "2026-12-08T00:23:00+00:00", "papers": [{"doi": "10.1000/abc"}]}
        candidates = {"generated_at": "2026-12-08T00:24:00+00:00", "candidates": []}
        import json
        page = ('<script id="domain-expert-papers-data" type="application/json">' + json.dumps(updates)
                + '</script><script id="domain-expert-candidates-data" type="application/json">'
                + json.dumps(candidates) + '</script>')
        self.assertEqual(m.verify_datasets(page, updates, candidates), [])
        self.assertTrue(m.verify_datasets(page.replace("12-08", "12-07"), updates, candidates))
        self.assertTrue(m.verify_datasets(page.replace("10.1000/abc", "10.1000/xyz"), updates, candidates))
        self.assertTrue(m.verify_datasets("", updates, candidates))
