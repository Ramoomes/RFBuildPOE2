#!/usr/bin/env python3
"""Joint legal glove repair, route transfer, sparse Ferocity distributions and active/duration frontier."""
from pathlib import Path
import xml.etree.ElementTree as E
import hashlib,json,re,sys
V,O=map(Path,sys.argv[1:]);O.mkdir(parents=True,exist_ok=True)
ROOT=V/'root';bases={'bal':Path('/tmp/kitava-v26/root/master/Presets/v2.6/R26G000.xml'),
 'deep':Path('/tmp/kitava-v26/root/master/Presets/v2.6/R26G005.xml'),
 'wide':Path('/tmp/kitava-v26/root/technical/NBT_M000_1_0.xml'),
 'crit':Path('/tmp/kitava-v26/geometry/Trials/Y003.xml')}
cfg=[]
def it(x,n):return x.find(f'Items/Item[@id="{n}"]')
def donor(x,n,kind):
 if kind=='base':return
 b=E.parse(ROOT/'legal_fixtures'/(f'F1{2 if kind=="fast" else 0}0.xml')).getroot()
 h=it(b,19).text
 cur=it(x,n).text; match=re.findall(r'(?m)^\{corrupted\}.*$',cur)
 h=re.sub(r'(?m)^\{corrupted\}.*\n','',h);h=re.sub(r'(?m)^Implicits: \d+$','Implicits: '+str(len(match))+('' if not match else '\n'+'\n'.join(match)),h)
 h=h.replace('Corrupted\n','')
 if 'Corrupted' in cur:h+='Corrupted\n'
 it(x,n).text=h
def save(key,b,drop,add,choices):
 x=E.parse(bases[b]).getroot();g=it(x,3)
 g.text=g.text.replace({'fast':'{desecrated}Damaging Ailments deal damage 17% faster\n','mag':'32% increased Magnitude of Ailments you inflict\n'}[drop],'')
 if add:g.text=g.text.replace('27% increased Curse Magnitudes\n','27% increased Curse Magnitudes\n{suffix}30% increased Duration of Damaging Ailments on Enemies\n')
 if 'Corrupted\n' not in g.text:g.text=g.text.rstrip()+'\nCorrupted\n'
 for n,mode in choices.items():donor(x,n,mode)
 for s in ('Tree/Spec','Skills/SkillSet','Items/ItemSet','Config/ConfigSet'):x.find(s).set('title','Kitava RF v2.7 Joint '+key)
 p=O/(key+'.xml');p.write_bytes(E.tostring(x));cfg.append(dict(id=key,chassis=b,removed_prefix=drop,add_duration_suffix=add,jewels=choices,sha256=hashlib.sha256(p.read_bytes()).hexdigest()))
for b,ns in {'bal':(19,20,22,23,24,30,31),'deep':(22,23,30,31),'wide':(19,20,22,23,24,30,31),'crit':(19,20,22,23,24,30,31)}.items():
 sets=[(0,0),(2,0),(2,2),(4,0),(4,2),(6,0),(7,0)] if b in ('bal','wide') else [(0,0),(2,0),(4,0)]
 for a,c in sets:
  for drop in ('fast','mag') if b in ('bal','wide') else ('fast',):
   for add in (False,True) if b=='bal' else (True,):
    if a+c>len(ns):continue
    k=f'J_{b}_{drop}_{int(add)}_{a}_{c}'
    m={n:'fast' for n in ns[:a]};m.update({n:'long' for n in ns[a:a+c]});save(k,b,drop,add,m)
(O/'manifest.json').write_text(json.dumps(cfg,indent=2))
