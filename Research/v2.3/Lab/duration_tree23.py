#!/usr/bin/env python3
"""Legal same-point candidate transformations. Costs of jewel permutations unknown."""
from pathlib import Path
from xml.etree import ElementTree as X
import csv,sys,json
r=Path(sys.argv[1]);p=Path(sys.argv[2]); files=list((r/'Duration_Replay').glob('*.xml'))
o=r/'Duration_Tree_Replay';o.mkdir(exist_ok=True)
names=['T001_Y001_eternal_ignite','T010_Y001_topbf_eternal','T017_Y005_eternal_ignite','T026_Y005_topbf_eternal']
families=[
 ('slowburn',(),(),True),
 ('swapspeed2',(36325,12245),(9324,30334),False),
 ('swapspeed2_slowburn',(36325,12245),(9324,30334),True),
 ('swapBlock',(6133,36325),(9324,30334),False),
 ('swapBlock_slowburn',(6133,36325),(9324,30334),True),
 ('swapFast1',(36325,),(9324,),False),
 ('swapFast1_slowburn',(36325,),(9324,),True),
]
t=json.load(open(p/'src/TreeData/1_0/tree.json'))['nodes'];g={int(i):set(int(x['id']) for x in n['connections']) for i,n in t.items()}
for i,v in list(g.items()):
 for j in v:g.setdefault(j,set()).add(i)
k=0; defs=[]
for n in names:
  b=r/'Duration_Replay'/f'{n}.xml'
  for c,z,a,slow in families:
   x=X.parse(b).getroot();tree=x.find('Tree/Spec');old=set(map(int,tree.get('nodes').split(',')))
   assert set(z)<=old and not set(a)&old
   v=old.difference(z).union(a);assert len(v)==len(old)
   todo=list(set(a))
   while todo:
    u=todo.pop(0)
    assert g[u]&v
   # No quest nodes or ascendancy nodes touched, native verifies actual connectivity.
   assert not any((t[str(i)].get('ascendancyName') or t[str(i)].get('isQuestReward')) for i in (*z,*a))
   tree.set('nodes',','.join(map(str,sorted(v))))
   it=next(v for v in x.findall('Items/Item') if '\nMegalomaniac\n' in (v.text or ''))
   if slow:
    assert 'Allocates Burnout\n' in it.text
    it.text=it.text.replace('Allocates Burnout\n','Allocates Slow Burn\n')
   out=f'M{k:03}_{n[5:]}_{c}';q=o/f'{out}.xml';x.find('Build').set('mainSocketGroup','1')
   X.ElementTree(x).write(q,encoding='utf-8',xml_declaration=True)
   defs.append((out,n,c,' '.join(map(str,z)),' '.join(map(str,a)),'Megalomaniac replace Burnout, +20% Ignite magnitude and +20% duration; removes 15% faster' if slow else '',q.name))
   k+=1
with (r/'Duration_Tree_Inputs.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(('id','base','probe','remove','add','jewel_variant','filename'));w.writerows(defs)
print(k)
