#!/usr/bin/env python3
from pathlib import Path
from xml.etree import ElementTree as X
from automation23 import group,save,geminfo,int_repair
here=Path(__file__).resolve().parent; p=here.parent; e=p/'primary/engine'; prev=p/'previous'; g=geminfo(e)
out=here/'Manual_Curse_Replay';out.mkdir(exist_ok=True)
b={
 'E0027':prev/'Research/v2.2/Gear/Finalists/J0000.xml',
 'M009':here/'Duration_Tree_Replay/M009_Y001_topbf_eternal_swapspeed2_slowburn.xml',
 'Y001':prev/'Research/v2.2/Gear/Finalists/Y001.xml',
 'M023':here/'Duration_Tree_Replay/M023_Y005_topbf_eternal_swapspeed2_slowburn.xml',
 'Y017':prev/'Research/v2.2/Gear/Finalists/Y017.xml'}
for n,i in b.items():
 r=X.parse(i).getroot();int_repair(r,8); ss=r.find('Skills/SkillSet')
 for s in list(ss):
  if s[0].get('nameSpec')=='Withering Presence':
   s[0].set('level','20');s[0].set('quality','20')
   if n!='E0027':s.set('enabled','true')
  if s[0].get('nameSpec')=='Despair':ss.remove(s)
 group(r,g,'Despair',('Heightened Curse','Prolonged Duration II','Efficiency II','Focused Curse','Chaos Mastery'))
 save(r,out,f'BOSS_{n}_Manual_Despair')
