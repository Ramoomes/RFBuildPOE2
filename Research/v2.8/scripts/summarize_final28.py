#!/usr/bin/env python3
import csv,json,sys
from pathlib import Path
def read_native(path):
 return {x['id']:x for l in Path(path).read_text().splitlines() if l.startswith('REOPEN24\t') for x in [json.loads(l.split('\t',1)[1])]}
s,d=read_native(sys.argv[1]),read_native(sys.argv[2])
assert s and s.keys()==d.keys()
f=Path(sys.argv[3])
fields=('id','scope','native','Light_active','duration','Light_one','r1','r2','r3','r5','radius','move','EHP','Phys_Ward0','Phys_drained','Fire_drained','Cold_drained','Lightning_drained','Chaos_drained','regen','Spirit_free','res','points','asc','attributes','required','mechanics')
with f.open('w',newline='') as h:
 w=csv.DictWriter(h,fieldnames=fields);w.writeheader()
 for k,a in sorted(s.items()):
  b=d[k]
  keyset=('id','base','active','light','duration','radius','applied','move','regen','resists','spirit','ehp','pools','points','required','attributes')
  assert all(a[k]==b[k] for k in keyset),(k,a,b)
  assert a['base']=='RadiancePlayer' and not a['illegal'] and a['spirit']>=0 and 0<a['points']<=123 and 0<a['asc']<=8 and all(n>=m for n,m in zip(a['attributes'],a['required'])),(k,a)
  dr=a['pools']['drained']
  nom=a['light'];dur=a['duration']
  row=dict(id=k,scope='unverified gear; modelling only',native=a['active'],Light_active=nom,duration=dur,Light_one=nom*dur,
   r1=nom*min(dur,1),r2=nom*min(dur,2),r3=nom*min(dur,3),r5=nom*min(dur,5),radius=a['radius'],move=a['move'],
   EHP=a['ehp'],Phys_Ward0=a['pools']['reference']['Physical'],Phys_drained=dr['Physical'],Fire_drained=dr['Fire'],
   Cold_drained=dr['Cold'],Lightning_drained=dr['Lightning'],Chaos_drained=dr['Chaos'],regen=a['regen'],
   Spirit_free=a['spirit'],res='/'.join(map(str,a['resists'])),points=a['points'],asc=a['asc'],
   attributes='/'.join(map(str,a['attributes'])),required='/'.join(map(str,a['required'])),mechanics='{}')
  w.writerow(row)
  print(k,round(nom),round(nom*dur),round(dur,3),a['radius'],round(a['ehp']),dr['Physical'],a['regen'],a['move'])
print('native matched',len(s))
