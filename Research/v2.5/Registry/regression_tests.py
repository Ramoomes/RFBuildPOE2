#!/usr/bin/env python3
"""Fail-closed mechanics/preset validator and reproducible regressions (standard library only)."""
from pathlib import Path
import argparse, csv, json, re, math,sys,unittest
from collections import defaultdict,Counter
from xml.etree import ElementTree as X
ROMAN={'I':1,'II':2,'III':3,'IV':4,'V':5}
P=argparse.ArgumentParser()
P.add_argument('--root',type=Path,default=Path('.'))
P.add_argument('--registry',type=Path,default=Path('deliverables'))
P.add_argument('--public',type=Path)
O=P.parse_args()
R={r['english_name']:r for r in map(json.loads,(O.registry/'Support_Mechanics_Registry.jsonl').read_text().splitlines())}
A=json.loads((O.registry/'Audited_Active_Subskills.json').read_text())
def native(suffix,what="RESULT"):
 z={}
 for p in sorted(O.root.glob('Native_*'+suffix+'.log')):
  for l in p.open():
   if l.startswith(what+'\t'):
    v=json.loads(l.partition('\t')[2]);z[v.get('name') if what=='RESULT' else str((v.get('path'),v.get('name'),v.get('id')))]=v
 return z
S=native('Stable');D=native('Dev')
same=lambda a,b:math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-9)
def validate_claim(case):
 problems=[]
 sk=case['skill'];groups=case['supports'];oc=case.get('claimed',{})
 if len(groups)>case.get('sockets',5):problems.append('socket-count')
 families=set();colors=Counter();spirit=case.get('base_reservation',0)
 for d in groups:
  k=d['name'];x=R.get(k)
  if not x:problems.append('unknown:'+k);continue
  if d.get('tier')!=x['minimum_uncut_support_tier']:problems.append('tier:'+k)
  if x['minimum_uncut_support_tier'] and case.get('tier_ceiling',5)<x['minimum_uncut_support_tier']:problems.append('availability:'+k)
  if case.get('level',100)<x['minimum_character_level']:problems.append('char-level:'+k)
  if sk in x['data']['compatibility'] and not x['data']['compatibility'][sk]:problems.append('incompatible:'+k)
  if sk=='RadiancePlayer' and ('no_elemental' in x['affected_damage_and_penalty_tags'] or 'no_elemental_ailments' in x['affected_damage_and_penalty_tags']):problems.append('invalid-ignite:'+k)
  if oc.get(k) not in (False,None):
   if x['affected_damage_and_penalty_tags'] and oc[k] not in x['affected_damage_and_penalty_tags']:problems.append('type:'+k)
   for cond in x['required_evidence_conditions']:
    if not case.get('verifiedConditions',{}).get(cond):problems.append('condition:'+k+':'+cond)
  current=x['data']['category'] or [x['data']['gemFamily'] or x['english_name']]
  if not isinstance(current,list):current=[current]
  for family in current:
   if family in families:problems.append('duplicate-family:'+family)
   families.add(family)
  colors.update(x['attribute_budget_per_socket']);spirit+=x['additional_spirit']
 if spirit>case.get('available_spirit',99999):problems.append('spirit')
 for k,v in colors.items():
  if case.get('attributes',{}).get(k,99999)<v:problems.append('attribute:'+k)
 if sk in ('RadiancePlayer','SolarOrbPlayer'):
  if not case.get('from_item',True):problems.append('free-item-skill')
  if case.get('effective_level',0)>case.get('allowed_effective_base',99)+case.get('explicit_skill_level_bonuses',0):problems.append('item-level-cap')
 return problems
def metrics(row):
 return row['native'].get('activeIgnite',0),row.get('lightModel',{}).get('activeIgnite',0),row.get('lightModel',{}).get('IgniteDuration',0),row.get('lightModel',{}).get('AreaOfEffectRadiusMetres',0)
class TestRegistry(unittest.TestCase):
 def test_variants_and_tiers(self):
  expected={'Scouring Flame':None,'Brutality I':1,'Brutality II':2,'Pure Brutality':5,'Searing Flame I':2,'Searing Flame II':3,'Searing Flame III':4,'Ignite I':1,'Ignite II':3,'Ignite III':5,'Eternal Flame I':1,'Eternal Flame II':3,'Inferno':4,'Swift Affliction I':1,'Swift Affliction II':3,'Acute Affliction':5,'Fire Mastery':5,'Magnified Area II':3}
  self.assertEqual({k:R[k]['minimum_uncut_support_tier'] for k in expected},expected)
  self.assertEqual(R['Scouring Flame']['acquisition_category'],'Kalguuran_Remnant')
  self.assertEqual(len({x['id'] for x in R.values()}),len(R))
 def test_distinct_effects(self):
  keys=lambda x:set(R[x]['affected_damage_and_penalty_tags'])
  self.assertIn('fire_penalty',keys('Brutality II'));self.assertIn('no_elemental',keys('Pure Brutality'))
  self.assertIn('non_ailment_only',keys('Acute Affliction'));self.assertIn('ignite_refresh',keys('Inferno'))
  self.assertIn('supported_real_critical_hit',R['Inferno']['required_evidence_conditions'])
 def test_fail_closed_fixtures(self):
  cases=[
   ({'skill':'RadiancePlayer','supports':[{'name':'Fire Mastery','tier':1}]},'tier:Fire Mastery'),
   ({'skill':'RadiancePlayer','supports':[{'name':'Rapid Casting I','tier':1}]},'incompatible:Rapid Casting I'),
   ({'skill':'RadiancePlayer','supports':[{'name':'Inferno','tier':4}],'claimed':{'Inferno':'ignite_refresh'}},'condition:Inferno:supported_real_critical_hit'),
   ({'skill':'RadiancePlayer','supports':[{'name':'Acute Affliction','tier':5}],'claimed':{'Acute Affliction':'ignite'}},'type:Acute Affliction'),
   ({'skill':'RadiancePlayer','supports':[{'name':'Eternal Flame II','tier':3}],'tier_ceiling':1},'availability:Eternal Flame II'),
   ({'skill':'RadiancePlayer','supports':[{'name':'Ignite I','tier':1}],'attributes':{'STR':4}},'attribute:STR'),
   ({'skill':'RadiancePlayer','supports':[{'name':'Vitality I','tier':1}],'available_spirit':19},'spirit'),
   ({'skill':'RadiancePlayer','supports':[{'name':'Ignite I','tier':1},{'name':'Eternal Flame I','tier':1}],'sockets':1},'socket-count'),
   ({'skill':'RadiancePlayer','supports':[{'name':'Scouring Flame','tier':None},{'name':'Searing Flame III','tier':4}]},'duplicate-family:SearingFlame'),
   ({'skill':'RadiancePlayer','supports':[{'name':'Magnified Area II','tier':3},{'name':'Expanse','tier':1}]},'duplicate-family:IncreasedAreaOfEffect'),
   ({'skill':'SolarOrbPlayer','supports':[],'from_item':False},'free-item-skill'),
   ({'skill':'RadiancePlayer','supports':[],'effective_level':19,'allowed_effective_base':7,'explicit_skill_level_bonuses':1},'item-level-cap'),
   ({'skill':'RadiancePlayer','supports':[{'name':'Pure Brutality','tier':5}]},'invalid-ignite:Pure Brutality')]
  for case,err in cases:
   p=validate_claim(case)
   self.assertIn(err,p,str(case))
  self.assertEqual(validate_claim({'skill':'RadiancePlayer','supports':[{'name':'Ignite I','tier':1},{'name':'Eternal Flame I','tier':1}],'tier_ceiling':1,'attributes':{'STR':10},'sockets':2}),[])
 def test_native_specific(self):
  b=metrics(S['RB000']); fire=metrics(S['RF000'])
  for k in ['RB022','RB023','RF022','RF023']:self.assertEqual(metrics(S[k])[1],0)
  # More area provides width, not individually higher magnitude or different duration.
  self.assertAlmostEqual(metrics(S['RB016'])[1],b[1]);self.assertGreater(metrics(S['RB016'])[3],b[3])
  # Faster Ignite preserves one-application integral; actual client chance absent.
  for k in ['RB004','RB005','RB006']:
   a=metrics(S[k]);self.assertGreater(a[1],b[1]);self.assertLess(a[2],b[2]);self.assertTrue(same(a[1]*a[2],b[1]*b[2]))
  # Native game split with official 1.0 Wither, zero-state elsewhere.
  for k in ('WTHRB','WTHRF'):
   a=metrics(S[k+'0'])[1]
   self.assertTrue(same(metrics(S[k+'3'])[1],1.15*a));self.assertTrue(same(metrics(S[k+'10'])[1],1.5*a))
  self.assertEqual(S['SK_SolarOrb_0']['native']['itemSlot'],'Weapon 1')
  self.assertEqual(S['SK_SolarOrb_4']['native']['AverageHit'],0)
  self.assertTrue(S['SK_SolarOrb_3']['native']['fromItem'])
  self.assertEqual(S['SK_SolarOrb_3']['native']['effective'],S['SK_SolarOrb_0']['native']['effective'])
 def test_native_clipping(self):
  base=S['SK_TimeofNeed_0']['native']
  for name,dt in [('SK_TimeofNeed_1',30),('SK_TimeofNeed_2',40)]:
   r=S[name]['native'];self.assertEqual(r['SpiritUnreserved'],base['SpiritUnreserved']);self.assertEqual(r['mods']['cooldownRecovery'],dt);self.assertLess(r['Cooldown'],base['Cooldown'])
  for name in ('SK_WitheringPresence_1','SK_WitheringPresence_2'):
   self.assertEqual(S[name]['native']['supports'],[]);self.assertEqual(S[name]['native']['mods']['cooldownRecovery'],0)
 def test_same_pins_same_numerics(self):
  good=sorted(set(S)&set(D))
  self.assertGreaterEqual(len(good),35)
  # Same logger support set on canonical inputs; explicit read-back for attack statset.
  keys=('activeIgnite','IgniteDuration','AreaOfEffectRadiusMetres','SpiritUnreserved','effective','supports','AverageDamage','AverageHit','Cooldown')
  for k in good:
   for key in keys:
    x=S[k]['native'].get(key);y=D[k]['native'].get(key)
    self.assertTrue(same(x,y) if isinstance(x,(float,int)) and isinstance(y,(float,int)) else x==y,(k,key,x,y))
 def test_public_agreement(self):
  if O.public is None:self.skipTest('pass --public to run release synchrony')
  pub=O.public
  manifest=json.loads((pub/'Source/stage_manifest.json').read_text())
  pg={x['stage']:x for x in csv.DictReader((pub/'Progression.csv').read_text(encoding='utf-8-sig').splitlines())}
  codes={z['name']:z for z in manifest['metadata'].values() if 'name' in z}
  rows=list(csv.DictReader((pub/'Skills.csv').read_text(encoding='utf-8-sig').splitlines()))
  for id in sorted({x['stage'] for x in rows}):
   xp=X.parse(pub/'PoB'/f'{id}.xml')
   xp_groups={g[0].get('nameSpec'):g for g in xp.findall('Skills/SkillSet/Skill') if len(g)}
   b=json.loads((pub/'Planner'/f'{id}.build').read_text())
   by_plan={s['id']:s for s in b['skills']}
   stage_rows=[x for x in rows if x['stage']==id]
   for row in stage_rows:
    if row['skill_type']!='Support':continue
    k=row['skill_en'];p=row['parent_skill']
    target=xp_groups.get(p);self.assertIsNotNone(target,(id,p))
    want=R[k];self.assertNotEqual(target[0].get('nameSpec'),'')
    actual=next((s for s in target if s.get('nameSpec')==k),None)
    self.assertIsNotNone(actual,(id,p,k,'PoB missing'))
    plan0=next((v for v in by_plan.values() if v['id']==manifest['metadata'][p]['gameId']),None)
    self.assertIsNotNone(plan0,(id,p,'Planner missing'))
    item=next((t for t in plan0.get('support_skills',[]) if t['id']==want['game_metadata_id'].replace('/Gem/','/Gems/')),None)
    if item is None:item=next((t for t in plan0.get('support_skills',[]) if t['id']==want['game_metadata_id']),None)
    if item is None:
     # The project exporter can use the original canonical id seen in its own source metadata.
     want_meta=manifest['metadata'][k]['gameId'];item=next((t for t in plan0.get('support_skills',[]) if t['id']==want_meta),None)
    self.assertIsNotNone(item,(id,p,k,'Planner support missing'))
    tier=want['minimum_uncut_support_tier']
    if tier:
     raw=row['Uncut_Support_level'].strip()
     self.assertEqual(ROMAN.get(raw,int(raw) if raw.isdecimal() else None),tier,(id,p,k,'Skills.csv tier'))
     self.assertGreaterEqual(int(pg[id]['area']),want['catalogue_area_level_if_confirmed'] or 0,(id,k,'area gate'))
   if id in pg:self.assertGreaterEqual(int(float(pg[id]['Spirit_unreserved'])),0,id)
if __name__=='__main__':unittest.main(argv=[sys.argv[0]],verbosity=2)
