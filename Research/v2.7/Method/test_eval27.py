from pathlib import Path
import json,unittest
from jewel_eval27 import analyse
base=Path(__file__).resolve().parents[1];p=base/'Registry/Modifier_Pool_Source.csv'; cal=json.loads((base/'Registry/Jewel_Evaluator_Calibration.json').read_text())
inp=(base/'Method/Jewel_Input_Example.txt').read_text()
class Gate(unittest.TestCase):
 def test_campaign(self):
  a=analyse(inp,p,cal,'L29',2,1.0)
  self.assertEqual(a['prefixes'],2);self.assertEqual(a['suffixes'],2)
  self.assertAlmostEqual(a['native_active_additive_estimate'],697.93,places=2)
  self.assertEqual(a['flammability_stat_added'],14)
  self.assertFalse(a['possible_excess_or_group_collision'])
 def test_affix_sides(self):
  a=analyse(inp,p,cal,'L44',8,2.0)
  self.assertEqual(a['optimistic_max_points_before_route_benefits'],3)
  self.assertTrue(a['route_decision'].startswith('does not clear'))
 def test_unknown_and_invalid(self):
  a=analyse('Ruby\n70% increased Light Radius',p,cal,'G000',2,None)
  self.assertEqual(a['native_active_additive_delta_pct'],0)
  self.assertEqual(a['attr_lines'][0]['pool_status'],'not_in_selected_pool')
  self.assertRaises(ValueError,analyse,'Fictional jewel',p,cal,'G000',0,None)
 def test_both_against_measured(self):
  a=analyse('Ruby\n12% increased Fire Damage\n12% increased Ignite Magnitude',p,cal,'L65',0,None)
  measured=cal['L65']['validation_both']
  self.assertLess(abs(a['native_active_additive_estimate']-measured),.008*measured)
 def test_no_cadence(self):
  a=analyse('Ruby\n14% increased Flammability Magnitude',p,cal,'G000',0,None)
  self.assertEqual(a['native_active_additive_delta_pct'],0)
  self.assertEqual(a['flammability_stat_added'],14)
  self.assertIn('not an exact jewel substitution',a['model_scope'])
 def test_spoilage(self):
  a=analyse(inp+'\nCorrupted',p,cal,'L29',None,None)
  self.assertTrue(a['corrupted'])
if __name__=='__main__':unittest.main(verbosity=2)
