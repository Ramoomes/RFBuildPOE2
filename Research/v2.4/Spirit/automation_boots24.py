"""Diagnostic fixtures from public base, only legally existing options; no synthetic market prices."""
from pathlib import Path
from xml.etree import ElementTree as X
import argparse,json
p=argparse.ArgumentParser();p.add_argument('fixtures',type=Path);p.add_argument('catalogue',type=Path);args=p.parse_args()
C=json.loads(next(z.partition('\t')[2] for z in args.catalogue.open() if z.startswith('CATALOG\t')))
D={}
for y in C.values():
 n=y['name']
 if n not in D or D[n]['tier']<y['tier']:D[n]=y
O=args.fixtures
def gem(g,n,l):
 a=D[n]
 return X.SubElement(g,'Gem',dict(nameSpec=n,gemId=a['id'],skillId=a['effect'],variantId=a['variantId'],level=str(l),quality='0',enabled='true'))
boots={
 'Decompose':('''Rarity: UNIQUE
Corpsewade
Iron Greaves
Quality: 20
Implicits: 1
Grants Skill: Level 20 Decompose
10% increased Movement Speed
45% increased Armour
+8 to Strength
Trigger Decompose every 1.2 metres travelled''',['Deadly Poison II','Chaos Mastery','Magnified Area II','Prolonged Duration II']),
 'Flamewalker':('''Rarity: UNIQUE
Birth of Fury
Stone Greaves
Quality: 20
Implicits: 1
Grants Skill: Level 20 Flamewalker
20% increased Movement Speed
+55 to Armour
+55 to maximum Life
+26% to Fire Resistance
+25% of Armour also applies to Fire Damage
Flammability cannot be inflicted on you''',['Eternal Flame II','Fire Attunement','Magnified Area II','Searing Flame III']),
}
for name,(tx,supports) in boots.items():
 for mode,su in [('base',[]),('four',supports)]:
  r=X.parse(O/'SP_BASE.xml').getroot();items=r.find('Items');sid=items.find('ItemSet/Slot[@name="Boots"]').get('itemId')
  items.find('Item[@id="'+sid+'"]').text='\n'+tx+'\n'
  g=X.SubElement(r.find('Skills/SkillSet'),'Skill',dict(label=name,enabled='true',mainActiveSkill='1',mainActiveSkillCalcs='1',includeInFullDPS='false',set1='true',set2='false',set3='false',source=f'Item:{sid}:'+ ', '.join(tx.splitlines()[1:3]),slot='Boots'))
  gem(g,name,20)
  for su0 in su: gem(g,su0,1)
  X.ElementTree(r).write(O/f'AUTO_{name}_{mode}.xml',encoding='utf-8',xml_declaration=True)
for name,lev,supports in [('Wind Dancer',12,['Controlled Destruction','Magnified Area II']),('Raging Spirits',20,['Minion Mastery','Feeding Frenzy II']),('Herald of Ash',20,[])]:
 r=X.parse(O/'SP_BASE.xml').getroot()
 g=X.SubElement(r.find('Skills/SkillSet'),'Skill',dict(label=name,enabled='true',mainActiveSkill='1',mainActiveSkillCalcs='1',includeInFullDPS='false',set1='true',set2='false',set3='false'))
 gem(g,name,lev)
 for n in supports:
  if n in D:gem(g,n,1)
 X.ElementTree(r).write(O/f'AUTO_{name.replace(" ","")}.xml',encoding='utf-8',xml_declaration=True)
