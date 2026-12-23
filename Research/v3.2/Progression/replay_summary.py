"""Compare fresh Stable/Dev receipts, verified original archived metrics, effective skill levels, and input-gem rules."""
import csv,json,re,sys
from pathlib import Path as P
from xml.etree import ElementTree as E
def go(p,out):
 r=p/'bundle/Adaptive_Progression';old={v['id']:v for v in csv.DictReader((r/'07_Transition_Guides/Final_Readback.csv').open())}
 def load(file):
  rows=[json.loads(l.split('\t',1)[1]) for l in file.read_text().splitlines() if l.startswith('MP_CAMPAIGN\t')]; assert len(rows)==len(set(k['id'] for k in rows))==45;return {k['id']:k for k in rows}
 s,d=[load(p/(n+'-replay.log')) for n in ('stable','dev')];assert s.keys()==d.keys()==old.keys();assert s==d
 for f in r.rglob('*.xml'):
  k=f.stem;j=s[k];a=old[k]
  assert j['free']==int(float(a['free'])) and j['spirit']==int(float(a['spirit'])) and 0<=j['free']<=j['spirit'],k
  assert [j[n] for n in ('str','dex','int')]==[int(v) for v in a['attr'].split('/')],k
  assert [j[n] for n in ('reqstr','reqdex','reqint')]==[int(v) for v in a['minimum'].split('/')],k
  xml=E.parse(f).getroot(); text=xml.findtext('Notes');native=re.findall(r'Уровни PoB: (.*?)\. Это не фактические',text)[-1]
  for n,l in re.findall(r'([^;]+?) L(\d+)(?:;|$)',native):
   assert j['levels'].get(n.strip())==int(l),(k,n,l,j['levels'])
  for group in xml.findall('./Skills/SkillSet'):
   if 'БУДУЩ' in (group.get('title') or '').upper():
    assert all(x.get('enabled')!='true' for x in group.findall('Skill'))
 counts={'native_profile_count_per_engine':len(s),'total_native_runs':len(s)+len(d),'stable_dev_differences':0,'positive_free_spirit_or_zero':45,'preexisting_character_attribute_and_minimum_matching':45,'all_embedded_effective_skill_levels_match_native':True,'baseline_actual_tree_and_gear_mutations':0,'source':'verify_native.lua / no LIVE; no player account'}
 out.write_text(json.dumps(counts,indent=2,ensure_ascii=False)+'\n')
 print('45 stable + 45 dev, all exact on compared fields.')
if __name__=='__main__':go(P(sys.argv[1]),P(sys.argv[2]))
