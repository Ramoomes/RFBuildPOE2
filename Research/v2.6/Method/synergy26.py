#!/usr/bin/env python3
"""Recap and compare Duskblight branches. Indices refer to v2.5 donor fixtures only."""
from pathlib import Path
import xml.etree.ElementTree as E
import sys,re,json,hashlib
prior,dest=map(Path,sys.argv[1:3]);dest.mkdir(exist_ok=True,parents=True)
def item(root,i):return root.find(f'Items/Item[@id="{i}"]')
cfgs=[]
for base in ['M000','M004','K115']:
 for sock in [1,2]:
  for res in (['unchanged','ringFireToCold','coldSeal1','coldSeal2'] if base=='M000' else (['unchanged','coldSeal1'] if base=='M004' else ['ringIntToCold','coldSeal3','ringIntToColdWithSeal'])):
   root=E.parse(prior/f'DUSK_{base}.xml').getroot()
   i=item(root,2)
   txt=i.text.replace('Implicits: 1',f'Quality: 20\nSockets: {" ".join(["S"]*sock)}\n'+'Rune: Perfect Body Rune\n'*sock+f'Implicits: 2\n{{enchant}}{{rune}}+{90*sock} to maximum Life')
   if sock==2:txt+='Corrupted\n'
   i.text=txt
   j=item(root,8)
   if res=='ringFireToCold': 
    assert '+45% to Fire Resistance' in j.text
    j.text=j.text.replace('{tags:fire}+45% to Fire Resistance','{tags:cold,resistance}+45% to Cold Resistance')
   if res.startswith('ringIntToCold'):
    assert '+47 to Intelligence' in j.text
    j.text=j.text.replace('{tags:fire}+47 to Intelligence','{tags:cold,resistance}+45% to Cold Resistance')
   n={'coldSeal1':1,'coldSeal2':2,'coldSeal3':3,'ringIntToColdWithSeal':1}.get(res,0)
   for k in [20,22,23][:n] if base!='K115' else [22,23,24][:n]:
    a=item(root,k);assert '+10% to Lightning Resistance' in a.text;a.text=a.text.replace('+10% to Lightning Resistance','+10% to Cold Resistance')
   key=f'DK_{base}_{sock}_{res}'
   f=dest/f'{key}.xml';f.write_bytes(E.tostring(root));cfgs.append(dict(id=key,base=base,sockets=sock,recap=res,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
(dest/'manifest.json').write_text(json.dumps(cfgs,indent=2))
