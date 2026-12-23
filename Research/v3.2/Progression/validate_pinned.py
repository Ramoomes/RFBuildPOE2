"""Read-only verification of the practical bundle and pinned game data. No personal file is printed."""
from pathlib import Path as P
import argparse,csv,hashlib,json,re
import xml.etree.ElementTree as E

def run(a,stable,dev):
 root=a/'Adaptive_Progression'; src=P(stable)/'src/Data'; src2=P(dev)/'src/Data'
 h=lambda b:hashlib.sha256(b).hexdigest()
 data=(src/'Gems.lua').read_text(); defs={}; family={}
 for rec in re.findall(r'\n\t\["[^"]+"\] = \{(.*?)\n\t\},',data,re.S):
  n=re.search(r'\bname = "(.+?)"',rec); t=re.search(r'Tier = (\d+)',rec)
  if n and t:defs[n[1]]=int(t[1])
  fam=re.search(r'gemFamily = "(.*?)"',rec)
  if n and fam:family[n[1]]=fam[1]
 rows=list(csv.DictReader((root/'07_Transition_Guides/Final_Readback.csv').open())); by={r['id']:r for r in rows}; assert len(by)==45
 same_game_files={name:h((src/name).read_bytes())==h((src2/name).read_bytes()) for name in ['Gems.lua','Bases/body.lua','Skills/act_str.lua','Skills/act_int.lua']};assert all(same_game_files.values())
 body=(src/'Bases/body.lua').read_text(); bases={}
 for line in re.findall(r'itemBases\[.*?\n\}',body,re.S):
  n=re.search(r'name = "([^"]+)"',line)
  if n and n[1] in ['Full Plate','Vaal Cuirass','Juggernaut Plate','Colosseum Plate','Ornate Plate']:
   req=re.search(r'req = \{ (.*?) \}',line)[1];bases[n[1]]=req
 tn=(src/'Skills/act_str.lua').read_text().split('skills["TimeOfNeedPlayer"] = {',1)[1].split('statSets =',1)[0];wp=(src/'Skills/act_int.lua').read_text().split('skills["WitheringPresencePlayer"] = {',1)[1].split('statSets =',1)[0]
 def gem(d,l):
  rec=re.search(r'\['+str(l)+r'\] = \{([^}]+)\}',d)[1];return list(map(int,re.search(r'levelRequirement = (\d+), spiritReservationFlat = (\d+)',rec).groups()))
 assert gem(tn,8)==[26,30] and gem(tn,10)==[36,30] and gem(wp,4)==[10,30]
 s=0;names=set();families=0;free=0;future=0;installed=0
 for f in root.rglob('*.xml'):
  x=E.parse(f).getroot(); note=x.findtext('Notes'); rr=by[f.stem];p=next(q for q in (a/'Planner_Install').glob('*.build') if q.stem==f.stem.replace('Kitava-Adaptive','Kitava-MP1')); pj=json.loads(p.read_text())
  assert pj['description']==note; assert all('Radiance' not in (q if isinstance(q,str) else q['id']) for q in pj['skills'])
  for n,t in re.findall(r'([A-Za-z][A-Za-z -]+[A-Za-z0-9]) \((?:T|Uncut Support )(\d+)',note):
   n=n.strip();assert n in defs and defs[n]==int(t),(n,t);s+=1;names.add(n)
  assert float(rr['free'])>=0 and float(rr['spirit'])>=float(rr['free']);free+=1
  skillsets=x.find('Skills')
  for group_set in skillsets.findall('SkillSet'):
   if ('БУДУЩ' in (group_set.get('title') or '').upper() or 'FUTUR' in (group_set.get('title') or '').upper()):
    for g in group_set.findall('Skill'):
     future+=1;assert g.get('enabled')!='true'
   if group_set.get('id')!=skillsets.get('activeSkillSet'):continue
   for group in group_set.findall('Skill'):
    if group.get('enabled')=='false':continue
    found=set()
    for g in group.findall('Gem'):
     if g.get('enabled')=='false' or not (g.get('skillId') or '').startswith('Support'):continue
     n=g.get('nameSpec');fam=family[n];assert fam not in found,(f.name,n,fam);found.add(fam);installed+=1
    families+=1
 return dict(embedded_support_tier_occurrences=s,distinct_named_supports=len(names),tier_mismatches=0,profiles_checked=free,spirit_nonnegative_profiles=free,active_groups=families,active_support_links=installed,duplicate_families=0,disabled_future_groups=future,pinned_game_files_parity=same_game_files,base_requirements=bases,TimeOfNeed_uncut8_char_reserve=gem(tn,8),TimeOfNeed_uncut10_char_reserve=gem(tn,10),WitheringPresence_uncut4_char_reserve=gem(wp,4),no_uncut_radiance_recommendations=True)
if __name__=='__main__':
 import sys;print(json.dumps(run(*map(P,sys.argv[1:4])),indent=2))
