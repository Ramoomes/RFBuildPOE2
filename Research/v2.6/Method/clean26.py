#!/usr/bin/env python3
from pathlib import Path
import sys,hashlib,json
import xml.etree.ElementTree as E
B,O=map(Path,sys.argv[1:]);O.mkdir(parents=True,exist_ok=True)
spec=[('G000','D000',False,False),('G002','D000',True,False),('G004','D005',False,False),('G005','D006',False,False),('G008','D006',False,True)]
rows=[]
for key,src,atd,flesh in spec:
 x=E.parse(B/f'R26{src}.xml').getroot()
 def item(k):return x.find(f'Items/Item[@id="{k}"]')
 item(2).text=item(2).text.replace('+130 to Armour','+190 to Armour')
 item(7).text=item(7).text.replace('Catalyst: Flesh\nCatalystQuality: 20\n','')
 if not flesh:item(8).text=item(8).text.replace('Catalyst: Flesh','Catalyst: Neural')
 if atd:item(17).text=item(17).text.replace('Notable Passive Skills in Radius also grant Gain 4% of Damage as Extra Fire Damage','Small Passive Skills in Radius also grant +8 to maximum Life')
 g=x.find('Tree/Spec/Overrides/AttributeOverride')
 dex=g.get('dexNodes').split(',');rest=g.get('intNodes').split(',')
 assert dex==['54232','41646','51048'] and rest[0]=='28510'
 g.set('dexNodes','');g.set('intNodes',','.join(rest[1:]));g.set('strNodes',g.get('strNodes')+','+','.join(dex+[rest[0]]))
 p=O/f'R26{key}.xml';p.write_bytes(E.tostring(x));rows.append(dict(id=p.stem,sha256=hashlib.sha256(p.read_bytes()).hexdigest(),donor=src,flesh_ring=flesh,flat_atd=atd))
(O/'manifest.json').write_text(json.dumps(rows,indent=2))
