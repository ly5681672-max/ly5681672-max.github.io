import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import sync_domain_experts as module
class ExpertResearchProfileTests(unittest.TestCase):
    def person(self,pid): return {'id':pid,'group':'ai'}
    def test_all_five_profiles_exist(self):
        for pid in ('xiao_jianping','zhao_zhijian','liu_zhen_ecust','li_weixue','ouyang_runhai'):
            self.assertIn(pid,module.EXPERT_RESEARCH_PROFILES)
    def test_liu_rejects_unrelated_organic_reaction(self):
        self.assertIsNone(module.match_expert_profile(self.person('liu_zhen_ecust'),
          'Mechanism and reactivity in the Morita–Baylis–Hillman reaction',
          'Accurate computations reveal the mechanism.'))
    def test_liu_accepts_olefin_polymerization(self):
        self.assertIsNotNone(module.match_expert_profile(self.person('liu_zhen_ecust'),
          'Interpretable machine learning for ethylene polymerization catalyst discovery',
          'DFT descriptors guide catalyst screening.'))
    def test_xiao_accepts_microkinetics(self):
        self.assertEqual(module.match_expert_profile(self.person('xiao_jianping'),
          'A microkinetic model for heterogeneous catalytic reaction pathways','')['match_type'],'direct')
    def test_zhao_accepts_multiscale_catalysis(self):
        self.assertIsNotNone(module.match_expert_profile(self.person('zhao_zhijian'),
          'Multiscale simulation of heterogeneous catalytic processes',''))
    def test_li_accepts_metal_oxide_and_ftir_catalysis(self):
        for title in ('In Situ Spectroscopic Characterization and Theoretical Calculations Identify Partially Reduced ZnO/Cu Interfaces for Methanol Synthesis from CO2',
                      'Synthesis of Iron-Carbide Nanoparticles: Identification of the Active Phase and Mechanism of Fe-Based Fischer-Tropsch Synthesis'):
            self.assertIsNotNone(module.match_expert_profile(self.person('li_weixue'),title,''))
    def test_li_and_ouyang_accept_sisso(self):
        for pid in ('li_weixue','ouyang_runhai'):
            self.assertIsNotNone(module.match_expert_profile(self.person(pid),
              'SISSO: symbolic regression for catalytic materials descriptors',''))
    def test_ouyang_accepts_adjacent_method_work(self):
        self.assertEqual(module.match_expert_profile(self.person('ouyang_runhai'),
          'Machine learning and molecular dynamics analysis of V2O5 Raman spectra','')['match_type'],'adjacent_method')
    def test_unknown_expert_keeps_general_pipeline(self):
        self.assertEqual(module.match_expert_profile(self.person('other'),'Catalysis machine learning','')['match_type'],'general')
if __name__=='__main__': unittest.main()
