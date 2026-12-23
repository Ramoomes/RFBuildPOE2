#!/usr/bin/env python3
"""Controls removing explicit Conquerors of Wraeclast dependencies; not a future Standard promise."""
import xml.etree.ElementTree as E,json,re,hashlib,sys
from pathlib import Path
source,out,donor=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
cases=[]
for sid in ['M000','M004']:
 for wand in ['six_perfect','five_greater']:
  for plus in [2,6]:
   x=E.parse(source/(sid+'.xml')).getroot()
   def item(id):return x.find(f'Items/Item[@id="{id}"]')
   j=item(18); j.text=item(19).text
   if sid=='M000':
    item(7).text=item(7).text.replace('{tags:conquerors_vampire_mod}20% increased bonuses gained from left Equipped Ring','{tags:cold,resistance}+44% to Cold Resistance')
   else:
    item(7).text=item(7).text.replace('{tags:conquerors_vampire_mod}20% increased bonuses gained from left Equipped Ring','{tags:chaos,resistance}+27% to Chaos Resistance')
   # Pure ordinary alternative: five-Greater on the retained five-socket identity from verified v2.5 economy, supplied explicitly when available.
   if wand=='five_greater':
    item(5).text=E.parse(donor).find('Items/Item[@id="5"]').text
   if plus==2:
    z=item(6);z.text=z.text.replace('+6 to Level of all Fire Skills','+2 to Level of all Fire Skills').replace('Take 102 Fire Damage','Take 100 Fire Damage').replace('+11 to Spirit','+14 to Spirit').replace('Corrupted\n','')
   x.find('Tree/Spec').set('title','Research carry-over proxy')
   key=f'Portable_{sid}_{wand}_FF{plus}'
   f=out/(key+'.xml');f.write_bytes(E.tostring(x));cases.append(dict(id=key,parent=sid,wand=wand,amulet=plus,market='unquoted full basket',sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
(out/'manifest.json').write_text(json.dumps(cases,indent=2))
