#!/usr/bin/env python3
"""Build controlled one-slot/pair probes using only a current template (no legacy union)."""
from pathlib import Path
import xml.etree.ElementTree as E, re, json, hashlib, sys
dest,P,B=map(Path,sys.argv[1:4]); dest.mkdir(exist_ok=True,parents=True)
names={'xoph':('amulet',"Xoph's Blood",6),'calamity':('body','The Coming Calamity',1),'kal':('ring',"Kalandra's Touch",9),'gloom':('body','Gloomform',1),'blue':('gloves','Blueflame Bracers',3),'dusk':('boots','Duskblight',2),'sole':('belt',"Solerai's Radiance",7),'sin':('ring','Original Sin',8),'rath':('focus','Rathpith Globe',13),'rise':('shield','Rise of the Phoenix',13),'sentry':('staff','The Sentry',14),'thread':('focus','Threaded Light',13),'oak':('shield','Oaksworn',13),'mahux':('shield',"Mahuxotl's Machination",13)}
def variant(name):
 cat,title,id=names[name]
 arr=(P/f'{cat}.lua').read_text()
 blocks=re.findall(r'\[\[(.*?)\]\]',arr,re.S)
 b=next(s.strip().splitlines() for s in blocks if s.strip().splitlines()[0]==title)
 v=sum(i.startswith(('Version:','Variant:')) for i in b)
 out=['','Rarity: UNIQUE',title]
 for line in b[1:]:
  if line.startswith(('Version:', 'Variant:', 'Source:', 'League:')): continue
  a=re.search(r'\{version:([\d,]+)\}',line)
  if a and v not in map(int,a[1].split(',')):continue
  a=re.search(r'\{variant:([\d,]+)\}',line)
  if a and v not in map(int,a[1].split(',')):continue
  line=re.sub(r'\{(?:version|variant):[^}]+\}','',line)
  line=re.sub(r'\((-?\d+)-(-?\d+)\)',lambda m:m[2],line)
  out.append(line)
 return id,'\n'.join(out)+'\n'
def it(x,i):return x.find(f'Items/Item[@id="{i}"]')
def slot(x,i):return x.find(f'Items/ItemSet/Slot[@name="{i}"]')
def apply(x,name):
 if name=='coldbelt':
  i=it(x,7);assert '+39% to Fire Resistance' in i.text;i.text=i.text.replace('+39% to Fire Resistance','+39% to Cold Resistance');return
 if name=='fire':
  slot(x,'Ring 2').set('itemId','0');return
 i,txt=variant(name)
 if name=='sentry':
  i=int(slot(x,'Weapon 1').get('itemId'))
  slot(x,'Weapon 2').set('itemId','0')
 it(x,i).text=txt
def parse(k):
 source,kinds=k.split(':')
 x=E.parse(B/f'{source}.xml').getroot()
 for k in kinds.split('+'):
  if k:apply(x,k)
 return x,source,kinds
cases=[
 ('XOPH_FIRE','M000:xoph+coldbelt+kal'),('CAL_FIRE','M000:calamity+kal'),('XOPH_CHAOS','M000:xoph'),('KAL_FIRE','M000:kal'),
 ('BASE_M000','M000:'),('DUSK_M000','M000:dusk'),('DUSK_M004','M004:dusk'),('DUSK_K115','K115:dusk'),
 ('GLOOM','M000:gloom'),('SOLE','M000:sole'),('GLOOM_SOLE','M000:gloom+sole'),('GLOOM_SOLE_DUSK','M000:gloom+sole+dusk'),
 ('SIN_BLACK','M000:sin'),('SIN_FIRE','M000:sin+fire'),('BASE_FIRE','M000:fire'),
 ('BLUE_BLACK','M000:blue'),('BLUE_FIRE','M000:blue+fire'),('RATH','M000:rath'),
 ('RATH_M004','M004:rath'),('THREAD','M000:thread'),('THREAD_K115','K115:thread'),
 ('RISE_FIRE','M000:rise+fire'),('RISE_BLACK','M000:rise'),('OAK_M004','M004:oak'),
 ('SENTRY','M000:sentry'),('MAHUX','M000:mahux')
]
manifest=[]
for id,k in cases:
 x,s,kinds=parse(k); f=dest/f'{id}.xml'; f.write_bytes(E.tostring(x))
 manifest.append(dict(id=id,base=s,steps=kinds,sha256=hashlib.sha256(f.read_bytes()).hexdigest(),ranged="upper-bound rolls, not current market observations"))
(dest/'manifest.json').write_text(json.dumps(manifest,indent=2))
