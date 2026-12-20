#!/usr/bin/env python3
"""Neutral exported fixtures. Comparative Blind never baked into PoB."""
import copy,sys,json,hashlib
from pathlib import Path
import xml.etree.ElementTree as E
src,prior,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
b=E.parse(prior).getroot(); manifest=[]
def item(t,n):return t.find(f'Items/Item[@id="{n}"]')
for g in ('G000','G005'):
 for mode in ('short','long'):
  x=E.parse(src/('R26'+g+'.xml')).getroot()
  it=item(x,3); assert '{desecrated}Damaging Ailments deal damage 17% faster' not in it.text
  if not it.text.endswith('Corrupted\n'):it.text=it.text.rstrip()+'\nCorrupted\n'
  item(x,7).text=item(b,7).text
  x.find('Skills/SkillSet').append(copy.deepcopy(b.find('Skills/SkillSet/Skill[@slot="Belt"]')))
  for n in (19,30) if g=='G000' else (30,31):
   j=item(x,n);assert 'Implicits: 0' in j.text and 'Rarity: RARE' in j.text and 'Corrupted' not in j.text
   j.text=j.text.replace('Implicits: 0','Implicits: 1\n{corrupted}+7% to Chaos Resistance')+'Corrupted\n'
  if mode=='long':
   for n in (19,20,22,23,24,30,31) if g=='G000' else (22,23,30,31):
    j=item(x,n)
    j.text=j.text.replace('Damaging Ailments deal damage 6% faster','9% increased Duration of Damaging Ailments on Enemies')
  k=f'{g}_reactive_{mode}';assert all('conditionEnemyBlinded' not in e.get('name','') for e in x.findall('Config/ConfigSet/Input'))
  for p in ['Tree/Spec','Items/ItemSet','Skills/SkillSet','Config/ConfigSet']:x.find(p).set('title','RF v2.7 '+k)
  q=out/(k+'.xml');q.write_bytes(E.tostring(x));assert b'Fire Penetration II' not in q.read_bytes()
  manifest.append(dict(id=k,baseline=g,speed=mode,sha256=hashlib.sha256(q.read_bytes()).hexdigest(),blind_exported=False))
(out/'Manifest.json').write_text(json.dumps(manifest,indent=2))
