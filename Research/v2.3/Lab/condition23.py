#!/usr/bin/env python3
from pathlib import Path
from xml.etree import ElementTree as X
from automation23 import group,save,geminfo,int_repair

here=Path(__file__).resolve().parent; p=here.parent; engine=p/'primary/engine'; prev=p/'previous'; g=geminfo(engine)
O=here/'Conditional_Replay';O.mkdir(exist_ok=True)
bases={
 'E0027':prev/'Research/v2.2/Gear/Finalists/J0000.xml',
 'Y001_Long':here/'Duration_Replay/T001_Y001_eternal_ignite.xml',
 'Y005_Long':here/'Duration_Replay/T017_Y005_eternal_ignite.xml',
 'N0002':prev/'Research/v2.2/Gear/Finalists/N0002.xml',
 'Y017':prev/'Research/v2.2/Gear/Finalists/Y017.xml',
 'Y005_SlowBurn':here/'Duration_Tree_Replay/M014_Y005_eternal_ignite_slowburn.xml'}
for b,ip in bases.items():
 for w in (False,True):
  r=X.parse(ip).getroot();sk=r.find('Skills/SkillSet');int_repair(r,8)
  for s in list(sk):
   if not len(s):continue
   if s[0].get('nameSpec')=='Despair' or s[0].get('nameSpec')=='Time of Need': sk.remove(s)
   elif s[0].get('nameSpec')=='Withering Presence':
    s.set('enabled',str(w).lower());s[0].set('level','20');s[0].set('quality','20')
  # Skill level 20 Despair, with its native Int gate; no bypass.
  group(r,g,'Blasphemy',('Heightened Curse','Magnified Area II'))
  X.SubElement(sk[-1],'Gem',dict(g['Despair'],level='20',quality='20'))
  save(r,O,f'CURSE_{b}_{"wither" if w else "only"}')
for b in ('E0027','Y005_Long','Y005_Burst'):
 for x in ('FrostflameNova','Volcano'):
  r=X.parse(here/'Automation_Replay'/f'BOSS_{b}_{x}.xml').getroot()
  sk=r.find('Skills/SkillSet/Skill/Gem[@nameSpec="'+('Frostflame Nova' if x=='FrostflameNova' else x)+'"]')
  sk.set('skillPart','2');sk.set('skillPartCalcs','2')
  save(r,O,f'BOSS_{b}_{x}_sub2')
for b in ('E0027','Y005_Long'):
 r=X.parse(here/'Automation_Replay'/f'BOSS_{b}_Leylines.xml').getroot()
 if b!='E0027':
  sk=r.find('Skills/SkillSet')
  for s in list(sk):
   if s[0].get('nameSpec')=='Time of Need': sk.remove(s)
 save(r,O,f'LEYLINES_{b}')
