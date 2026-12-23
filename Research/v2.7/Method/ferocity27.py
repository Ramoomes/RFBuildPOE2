#!/usr/bin/env python3
"""Scoped current Basic Jewel candidates, with four explicit lines and affix sides."""
from pathlib import Path
from collections import Counter
from xml.etree import ElementTree as E
import sys,json,hashlib,itertools,re
old27,old25,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
d={x:old27/('R26'+x+'.xml') for x in ('G000','G004','G005')};d['K']=old25/'NBT_K115_1_2.xml'
g7=[19,20,22,23,24,30,31]
par={'elemental':('JewelElementalDamage','Prefix','12% increased Elemental Damage'),'ailment':('JewelAilmentEffect','Prefix','12% increased Magnitude of Ailments you inflict'),'F':('JewelFireDamage','Prefix','12% increased Fire Damage'),'I':('JewelIgniteEffect','Prefix','12% increased Ignite Magnitude'),'slow':('JewelElementalAilmentDuration','Suffix','9% increased Duration of Ignite, Shock and Chill on Enemies'),'quick':('JewelFasterAilments','Suffix','Damaging Ailments deal damage 6% faster'),'regen':('JewelLifeRegeneration','Suffix','9% increased Life Regeneration rate'),'max':('JewelMaximumFireResistance','Suffix','+1% to Maximum Fire Resistance'),'mana':('JewelDamagefromMana','Suffix','6% of Damage is taken from Mana before Life'),'ES':('JewelEnergyShield','Prefix','18% increased maximum Energy Shield')}
def item(t,n):return t.find(f'Items/Item[@id="{n}"]')
def shape(it,base,pp,ss,scale=None,q=60):
 names=[*pp,*ss]; sides=Counter(par[z][1] for z in names)
 if scale:sides['Suffix' if scale=='Prefixes' else 'Prefix']+=1
 assert sides['Prefix']<=2 and sides['Suffix']<=2
 s=it.text; implicit=re.findall(r'(?m)^\{corrupted\}.*$',s)
 quality='' # no refined catalysts or extra affix engineering in these tests
 hdr=['','Rarity: RARE','Delirium test '+base,base,'Item Level: 84']+(['Crafted: true'] if scale else [])+[f'Implicits: {len(implicit)}']
 lines=hdr+implicit+['{'+par[z][1].lower()+'}'+par[z][2] for z in names]
 if scale:lines.append('{crafted}{'+('suffix' if scale=='Prefixes' else 'prefix')+'}'+f'{q}% increased Effect of {scale}')
 if 'Corrupted' in s:lines.append('Corrupted')
 it.text='\n'.join(lines)+'\n'
 return dict(base=base,affixes=[par[i][0] for i in names],crafted=scale,q=q if scale else 0,implicit=implicit)
def apply(t,n,mode,q=60):
 it=item(t,n); assert it is not None and 'Rarity: RARE' in it.text
 m={'EP':('Emerald',['elemental','ailment'],['slow'],'Prefixes'),'ES':('Emerald',['elemental'],['slow','quick'],'Suffixes'),
    'EQA':('Emerald',['elemental','ailment'],['quick'],'Prefixes'),'ESA':('Emerald',['ailment'],['slow','quick'],'Suffixes'),
    'R':('Ruby',['F','I'],['regen'],'Prefixes'),'RG':('Ruby',['F'],['regen','max'],'Suffixes'),
    'RC':('Ruby',['F','I'],['max'],'Prefixes'),'R0':('Ruby',['F','I'],['regen','max'],None),
    'O':('Emerald',['elemental','ailment'],['slow','quick'],None),
    'S':('Sapphire',['ES','I'],['quick'],'Prefixes') }[mode]
 return shape(it,*m,q=q)
cases=[]
def emit(base,tag,choices):
 t=E.parse(d[base]).getroot()
 for st in ['Build','Tree/Spec','Items/ItemSet','Skills/SkillSet','Config/ConfigSet']:
  g=t.find(st);g.set('title','v2.7 '+tag)
 rs={}
 for (n,mode,q) in choices:rs[str(n)]=apply(t,n,mode,q)
 raw=E.tostring(t);p=out/(tag+'.xml');p.write_bytes(raw)
 cases.append(dict(id=tag,base=base,steps=rs,sha256=hashlib.sha256(raw).hexdigest()))
emit('G000','F00',[]);emit('G005','F50',[]);emit('K','T00',[])
for i,mode in enumerate(['EP','ES','EQA','ESA','R','RG','RC','R0','S']):
 for j,target in enumerate((19,22,24)):
  emit('G000',f'F1{i}{j}',[(target,mode,60)])
for count in (2,4,7):
 for mode in ('EP','EQA','ES','ESA','R','RC'):
  emit('G000',f'M_{mode}_{count}',[(i,mode,60) for i in g7[:count]])
for mode in ['EP','ES','EQA','R','RC']:
 for q in [40,60]:
  emit('G005',f'G5_{mode}_{q}',[(i,mode,q) for i in [22,23,30,31]])
for mode in ['EP','ES','EQA','ESA','R']:
 for typ,targets in [('all',g7),('natural',[19,20,24]),('tabula',None)]:
  t=E.parse(d['K']).getroot()
  if targets is None:targets=[int(z.get('itemId')) for z in t.findall('Items/ItemSet/Slot') if (z.get('name') or '').startswith('Body Armour Jewel Socket')]
  targets=[n for n in targets if n and 'Rarity: RARE' in (item(t,n).text or '')]
  emit('K',f'T_{mode}_{typ}',[(i,mode,60) for i in targets])
for p in ['G000','K']:
 for f in [40,50,60]:
  emit(p,f'quality_{p}_{f}',[(j,'EP',f) for j in ([19,22] if p=='G000' else [19,22,23,24])])
(out/'manifest.json').write_text(json.dumps(cases,indent=2))
