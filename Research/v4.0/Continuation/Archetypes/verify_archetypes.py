"""Portable static validation on the shipped A/B, not a game client or live price."""
from pathlib import Path
import base64,csv,hashlib,json,math,zlib,xml.etree.ElementTree as E
P=Path(__file__).resolve().parent
def main():
 t=list(csv.DictReader((P/'Pareto_by_context.csv').open()))
 k={r['id']:r for r in t}; assert len(t)==len(k)
 assert k['MPR_6']['nondominated_observed_projection']=='True'
 assert 'MPR_6' in k['MPR_7']['dominators_in_cohort'].split(';')
 for r in t:
  assert r['whole_kit_div']=='UNKNOWN' and r['client_kills_or_maps_per_hour']=='UNMEASURED'
  assert float(r['regen'])>=300 and float(r['dry_physical'])>=12000 and float(r['radius'])>=3.7 and float(r['ehp'])>=55000
  for dominator in filter(None,r['dominators_in_cohort'].split(';')):
   assert k[dominator]['cohort']==r['cohort']
  if r['id'].startswith('V4_'):
   assert r['cohort']!='neutral_archived_Pinnacle83'
   assert math.isclose(float(r['postmitigation_loss_180s']),float(r['regen'])+float(r['life'])/180)
 a,b=k['V4_Auto_Double_Boon_B19_D18'],k['V4_Auto_Double_Boon_1026k']; assert math.isclose(float(a['model']),float(b['model'])) and float(a['dry_physical'])>float(b['dry_physical'])
 assert k['V4_Auto_Boon_1009k']['expedition_boons_required']=='1' and a['expedition_boons_required']=='2'
 assert all(k[n]['time_of_need']=='1' and k[n]['withering']=='1' and k[n]['manual_curse_actions']=='0' for n in ('V4_Triple_NoBoons','V4_Triple_Ordinary','V4_Triple_Peak'))
 assert float(k['V4_Triple_NoBoons']['generic_life_recoup_pct'])==6 and float(k['V4_Triple_Ordinary']['generic_life_recoup_pct'])==0
 assert abs(float(k['V4_Triple_Peak']['model'])-953055.398)<.01 and abs(float(k['V4_Triple_Ordinary']['regen'])-300.3)<.01
 c=list(csv.DictReader((P/'moving_curse.csv').open()));assert len(c)==756 and len({r['profile'] for r in c})==9
 for r in c:
  inside,upper,early,app=[float(r[key]) for key in ['kill_lane_dynamic_m2_s','kill_lane_frozen_upper_m2_s','kill_before_exit_m2_s','application_lane_m2_s']]
  assert 0<=early<=inside+1e-7 and inside<=upper+1e-7 and upper<=app+1e-7
  assert app<=2*float(r['radius_m'])*float(r['walk_m_s_hyp'])+1e-7
 q=P/'Radius_Control'; m=json.loads((q/'Receipt.json').read_text())
 for name,sha in m['sha256'].items(): assert hashlib.sha256((q/name).read_bytes()).hexdigest()==sha
 xml=(q/'MPR_6_reconstructed.xml').read_bytes()
 assert zlib.decompress(base64.urlsafe_b64decode((q/'MPR_6_reconstructed.pob.txt').read_text().strip()))==xml
 x=E.fromstring(xml);assert len([i for i in x.findall('Items/Item') if '{prefix}6% increased Area of Effect' in (i.text or '') and '\nSapphire\n' in (i.text or '')])==6
 print(f'PASS: {len(t)} protected rows / {len(c)} geometry scenarios / max-radius import and code')
if __name__=='__main__':main()
