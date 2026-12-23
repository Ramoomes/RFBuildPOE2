#!/usr/bin/env python3
from pathlib import Path
import xml.etree.ElementTree as E,sys,hashlib,json
recap,defence,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
def tr(src):return E.parse(src).getroot()
def it(t,i):return t.find(f'Items/Item[@id="{i}"]')
c=[]
for src in ['DK_M000_1_coldSeal1','DK_M000_2_coldSeal1','DK_M004_1_unchanged','DK_M004_2_unchanged','DK_K115_1_ringIntToCold']:
 for changes in ['life','vitality','life_vitality','grand','grand_vitality']:
  if (src.startswith('DK_K115') and 'vitality' in changes) or (src.startswith('DK_K115') and 'grand' in changes): continue
  x=tr(recap/(src+'.xml')); d=tr(defence/'R26D006.xml')
  if ('life' in changes or 'grand' in changes) and 'M000' in src:it(x,3).text=it(d,3).text
  if 'vitality' in changes:it(x,1).text=it(d,1).text
  if 'grand' in changes:
   for i in [19,20,24]:it(x,i).text=it(d,i).text
   # restore cold without double crediting the replaced jewel's implicit.
   if 'M000' in src:it(x,8).text=it(x,8).text.replace('{tags:fire}+45% to Fire Resistance','{tags:cold,resistance}+45% to Cold Resistance')
  f=out/(src+'_'+changes+'.xml')
  f.write_bytes(E.tostring(x));c.append(dict(id=f.stem,parent=src,changes=changes,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
(out/'manifest.json').write_text(json.dumps(c,indent=2))
