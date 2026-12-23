#!/usr/bin/env python3
from pathlib import Path
import sys,hashlib,json
import xml.etree.ElementTree as ET
B,O=map(Path,sys.argv[1:]);O.mkdir(parents=True,exist_ok=True)
out=[]
spec=[('D000',False,False,False,False),('D005',True,True,False,False),('D006',True,False,True,False),('D007',True,True,True,False),('D012',False,False,False,True),('D013',False,True,False,True),('D015',False,True,True,True)]
for key,gs,fb,vt,atd in spec:
 x=ET.parse(B/'M000.xml').getroot()
 def i(k):return x.find(f'Items/Item[@id="{k}"]')
 i(3).text=i(3).text.replace('{fractured}49% increased Exposure Effect','{tags:life,resource}+159 to maximum Life')
 i(2).text=i(2).text.replace('Sekhema Sandals','Vaal Greaves').replace('{tags:defences,energy_shield}+60 to maximum Energy Shield','{tags:defences,armour}+130 to Armour').replace('Quality: 20','Item Level: 84\nQuality: 20').replace('+152 to maximum Life','+159 to maximum Life')
 i(8).text=i(8).text.replace('Catalyst: Neural','Catalyst: Flesh')
 if fb:i(7).text=i(7).text.replace('Implicits: 3','Catalyst: Flesh\nCatalystQuality: 20\nImplicits: 3')
 if vt:i(1).text=i(1).text.replace("Rune: The Greatwolf's Rune of Willpower","Rune: Atziri's Soul Core of Vitality",1).replace('{enchant}{rune}15% of Damage is taken from Mana before Life','{enchant}{rune}1% increased Maximum Life for each Corrupted Item Equipped\n{enchant}{rune}Corrupting will always result in change',1).replace('Implicits: 3','Implicits: 4',1)
 if gs:
  for k in [19,20,24]:
   i(k).text='\nRarity: UNIQUE\nGrand Spectrum\nRuby\nLimited to: 3\nImplicits: 0\n2% increased Maximum Life per socketed Grand Spectrum\n'
 if atd:i(17).text=i(17).text.replace('Notable Passive Skills in Radius also grant Gain 4% of Damage as Extra Fire Damage','Small Passive Skills in Radius also grant 1% increased maximum Life')
 f=O/f'R26{key}.xml';f.write_bytes(ET.tostring(x));out.append(dict(id=f.stem,gs=gs,flesh_belt=fb,vitality=vt,life_atd=atd,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
for base in ['M000','M004']:
 x=ET.parse(B/(base+'.xml')).getroot()
 g=x.find('Items/Item[@id="3"]')
 if base=='M000':
  g.text=g.text.replace('{fractured}49% increased Exposure Effect','{tags:life,resource}+159 to maximum Life')
 else:continue
 f=O/'R26LifeGloves.xml';f.write_bytes(ET.tostring(x));out.append(dict(id=f.stem,base=base,sha256=hashlib.sha256(f.read_bytes()).hexdigest()))
(O/'manifest.json').write_text(json.dumps(out,indent=2))
