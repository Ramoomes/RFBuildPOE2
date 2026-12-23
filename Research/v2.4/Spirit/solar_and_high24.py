from pathlib import Path
from xml.etree import ElementTree as X
import json
p=Path('fixtures')
D=json.loads(next(l.split('\t',1)[1] for l in open('catalog_stable.log') if l.startswith('CATALOG')))
g={a['name']:a for a in D.values() if a['tier'] or a['name']=='Solar Orb'}
m=json.loads(Path('manifest.json').read_text())
done={}
def gem(x,lev=1):
 a=g[x];return X.Element('Gem',dict(nameSpec=x,gemId=a['id'],skillId=a['effect'],variantId=a['variantId'],level=str(lev),quality='0',enabled='true'))
staff='''Rarity: UNIQUE
The Searing Touch
Pyrophyte Staff
Quality: 0
Implicits: 1
Grants Skill: Level 18 Solar Orb
54% more Spell Fire Damage
16% increased Cast Speed
100% increased Flammability Magnitude
100% increased effect of Socketed Soul Cores'''
for n in [20,35,50,65]:
 for j,su in enumerate([['Controlled Destruction','Fire Attunement'],['Controlled Destruction','Fire Attunement','Magnified Area II' if n>=35 else 'Magnified Area I']]):
  r=X.parse(p/f'C{n}_00.xml').getroot()
  gear=r.find('Items');iset=r.find('Items/ItemSet');gs=r.find('Skills/SkillSet')
  for y in list(gs):
   if y.get('slot') in ['Weapon 1','Weapon 2']:gs.remove(y)
  for s in list(iset):
   if s.get('name')=='Weapon 2':s.set('itemId','0')
  sl=iset.find('Slot[@name="Weapon 1"]')
  old=int(sl.get('itemId','0')) if sl is not None else 0
  i=old or max(int(x.get('id','0')) for x in gear.findall('Item'))+1
  v=gear.find(f'Item[@id="{i}"]')
  if v is None:v=X.SubElement(gear,'Item',id=str(i))
  v.text='\n'+staff+'\n'
  if sl is None:sl=X.SubElement(iset,'Slot',name='Weapon 1')
  sl.set('itemId',str(i))
  y=X.SubElement(gs,'Skill',dict(label='Solar Orb',enabled='true',mainActiveSkill='1',mainActiveSkillCalcs='1',includeInFullDPS='false',set1='true',set2='false',set3='false',source=f'Item:{i}:The Searing Touch, Pyrophyte Staff',slot='Weapon 1'))
  y.append(gem('Solar Orb',18))
  for t in su:y.append(gem(t))
  k=f'A{n}_SolarOrb_0_{j}'
  X.ElementTree(r).write(p/(k+'.xml'),encoding='utf-8',xml_declaration=True)
  done[k]={'mode':'campaign_active','level':n,'tierCeiling':m[f'C{n}_00']['tierCeiling'],'spell':'Solar Orb','gem_level':'item-adaptive','supports':su}
robe='''Rarity: RARE
Spirit supply diagnostic rare
Silk Robe
Item Level: 81
Quality: 20
Implicits: 0
+61 to Spirit
+130 to maximum Life
+30% to Fire Resistance
+30% to Cold Resistance
+30% to Lightning Resistance'''
r=X.parse(p/'GEAR_SP_TBE_VitalityII_Prism.xml').getroot()
sid=r.find('Items/ItemSet/Slot[@name="Body Armour"]').get('itemId')
r.find(f'Items/Item[@id="{sid}"]').text='\n'+robe+'\n'
X.ElementTree(r).write(p/'GEAR_SP_HighSpirit_Only.xml',encoding='utf-8',xml_declaration=True)
m.update(done);Path('manifest.json').write_text(json.dumps(m,sort_keys=True,indent=2)+'\n')
