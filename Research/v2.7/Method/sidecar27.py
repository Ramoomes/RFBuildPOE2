#!/usr/bin/env python3
"""Separate late precision artifacts/samples; not alterations of the pinned historical master."""
from pathlib import Path
from xml.etree import ElementTree as E
import sys,re,shutil
v,o=map(Path,sys.argv[1:]);o.mkdir(exist_ok=True,parents=True)
for p in (v/'economy/combined').glob('EC27_Rare_Repaired_hybrid*'):
 if p.name.endswith(('_q20_n6.xml',)):shutil.copy2(p,o/p.name)
x=E.parse(v/'root/legal_fixtures/T_EQA_all.xml').getroot()
def it(y,i):return y.find(f'Items/Item[@id="{i}"]')
for kind in ['Sapphire','Diamond']:
 import copy
 y=copy.deepcopy(x)
 it(y,17).text='\nRarity: RARE\nTechnical Local Lens\nTime-Lost '+kind+'\nItem Level: 80\nRadius: Small\nImplicits: 0\nNotable Passive Skills in Radius also grant 6% increased Ignite Magnitude\nNotable Passive Skills in Radius also grant 6% increased Magnitude of Ailments you inflict\nNotable Passive Skills in Radius also grant 5% increased Duration of Damaging Ailments on Enemies\n'+('24% increased Effect of Notable Passive Skills in Radius\n' if kind=='Sapphire' else 'Notable Passive Skills in Radius also grant 5% increased Duration of Ignite, Shock and Chill on Enemies\n')
 for n in [50,51]:
  z=it(y,n);cor=re.findall(r'(?m)^\{corrupted\}.*$',z.text)
  z.text='\nRarity: RARE\nTechnical Cap Diamond\nDiamond\nItem Level: 84\nImplicits: '+str(len(cor))+'\n'+(''.join(w+'\n' for w in cor))+'12% increased Ignite Magnitude\n12% increased Magnitude of Ailments you inflict\n+1% to Maximum Fire Resistance\nDamaging Ailments deal damage 6% faster\n'+('Corrupted\n' if 'Corrupted' in z.text else '')
 for s in ['Tree/Spec','Config/ConfigSet','Skills/SkillSet','Items/ItemSet']:y.find(s).set('title','TL comparison '+kind)
 (o/f'TL27_Capped_Technical_{kind}.xml').write_bytes(E.tostring(y))
