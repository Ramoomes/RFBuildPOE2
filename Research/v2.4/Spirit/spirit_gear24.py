"""Make native item-supply tests (no extra Spirit ad hoc mod; unverified market availability)."""
import argparse
from pathlib import Path
from xml.etree import ElementTree as X
import re,json
p=argparse.ArgumentParser();p.add_argument('fixtures',type=Path);a=p.parse_args()
O=a.fixtures
old=list(O.glob('GEAR_*.xml'))
for t in old:t.unlink()
def item(r,slot):
 sl=r.find('Items/ItemSet/Slot[@name="'+slot+'"]');assert sl is not None
 v=r.find('Items/Item[@id="'+sl.get('itemId')+'"]');return v
prism='''Rarity: UNIQUE
Prism Guardian
Intricate Crest Shield
Quality: 20
Implicits: 1
Grants Skill: Raise Shield
180% increased Armour and Energy Shield
+50 to Spirit
+25 to Dexterity
+18% to all Elemental Resistances
1% increased Spirit Reservation Efficiency of Buff Skills per 100 Maximum Life'''
case={}
for stem in ['SP_WBD','SP_WTBD','SP_TBE_VitalityII','SP_WBD_VitalityI']:
 for variant in ['Control','Carved','Prism','Blossom','NobleWolf','CarvedWolf']:
  r=X.parse(O/(stem+'.xml')).getroot()
  if variant in ['Carved','CarvedWolf','Blossom']:
   c=item(r,'Body Armour')
   q=c.text
   repl='Carved Majesty' if variant!='Blossom' else 'Rune of the Blossom'
   q=q.replace('Rune: Tecrod\'s Gaze','Rune: '+repl)
   q=re.sub(r'(?m)^\{enchant\}\{rune\}Regenerate 1.5% of maximum Life per second\n','',q)
   q=q.replace('Implicits: 3','Implicits: 2')
   c.text=q
  if variant=='Prism':
   w=item(r,'Weapon 2');w.text='\n'+prism+'\n'
  if variant in ['NobleWolf','CarvedWolf']:
   am=item(r,'Amulet');am.text=am.text.replace('Allocates Chakra of Sight','Allocates The Noble Wolf')
  P='GEAR_'+stem+'_'+variant
  case[P]={'mode':'gear_spirit','source':stem,'change':variant}
  X.ElementTree(r).write(O/(P+'.xml'),encoding='utf-8',xml_declaration=True)
with (O.parent/'manifest_gear.json').open('w') as f:json.dump(case,f,indent=2)
