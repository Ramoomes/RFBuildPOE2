#!/usr/bin/env python3
import sys,re,xml.etree.ElementTree as E
from pathlib import Path
p,S,out=map(Path,sys.argv[1:]);out.mkdir(parents=True,exist_ok=True)
G={}
for m in re.finditer(r'(?ms)^\t\["([^"\n]+)"\] = \{\n(.*?)^\t\},',S.read_text()):
 d=dict(re.findall(r'\b(name|grantedEffectId|variantId) = "([^"\n]+)"',m[2]))
 if set(d)=={'name','grantedEffectId','variantId'}:G[d['name']]={'nameSpec':d['name'],'gemId':m[1],'skillId':d['grantedEffectId'],'variantId':d['variantId']}
def group(x,slot=None,source=None):
 a=dict(enabled='true',mainActiveSkill='1',set1='true',set2='true',set3='true',includeInFullDPS='false')
 if slot:a.update(slot=slot,source=source)
 return E.SubElement(x.find('Skills/SkillSet'),'Skill',a)
def gem(g,n,L=1): E.SubElement(g,'Gem',dict(G[n],level=str(L),quality='0',enabled='true',count='1'))
def item(x,i):return x.find(f'Items/Item[@id="{i}"]')
for n in ('A000','A017','A018','B003','B008'):
 x=E.parse(p).getroot()
 for t in x.findall('.//*[@title]'):t.set('title',n+' automation audit')
 if n in ('A017','A018'):
  for i in (19,30,31):item(x,i).text='\nRarity: RARE\nAutomation Fire cap control\nRuby\nItem Level: 80\nImplicits: 0\n12% increased Elemental Damage\n12% increased Ignite Magnitude\n+1% to Maximum Fire Resistance\n9% increased Life Regeneration rate\n'
  item(x,13).text='\nRarity: UNIQUE\nSvalinn\nCrucible Tower Shield\nItem Level: 80\nQuality: 20\nSockets: S S\nRune: Perfect Body Rune\nRune: Perfect Body Rune\nImplicits: 3\n{enchant}{rune}+180 to maximum Life\nGrants Skill: Raise Shield\nGrants Skill: Level 18 Cast on Block\n+53 to maximum Runic Ward\n200% increased Armour\nChance to Block Damage is Lucky\nYou take 1% of damage from Blocked Hits\nCorrupted\n'
  d=group(x,'Weapon 2','Item:13:Svalinn, Crucible Tower Shield');gem(d,'Cast on Block',18)
  if n=='A017':
   gem(d,'Despair',14)
   for z in ('Boundless Energy II','Heightened Curse',"Doedre\'s Undoing",'Wasting Hex'):gem(d,z)
  else:
   gem(d,'Contagion',14)
   for z in ('Boundless Energy II','Energy Retention','Magnified Area II','Swift Affliction II'):gem(d,z)
 if n.startswith('B'):
  item(x,2).text='\nRarity: UNIQUE\nCorpsewade\nIron Greaves\nItem Level: 82\nQuality: 20\nImplicits: 1\nGrants Skill: Level 19 Decompose\n10% increased Movement Speed\n50% increased Armour\n+10 to Strength\nTrigger Decompose every 1.2 metres travelled\n'
  d=group(x,'Boots','Item:2:Corpsewade, Iron Greaves');E.SubElement(d,'Gem',dict(nameSpec='Decompose',skillId='CorpsewadeCorpseCloudPlayer',level='19',quality='0',enabled='true',count='1'))
  for z in ('Deadly Poison II','Chaos Mastery','Prolonged Duration II','Magnified Area II','Persistent Ground II'):gem(d,z)
  for d in x.findall('Skills/SkillSet/Skill'):
   g=d.find('Gem')
   if g is not None and g.get('nameSpec') in ('Time of Need','Withering Presence'):d.set('enabled','false')
  gem(group(x),'Sacrifice',14);gem(group(x),'Skeletal Brute' if n=='B003' else 'Skeletal Cleric',14)
  if n=='B008':
   d=group(x);gem(d,'Cast on Minion Death',14);gem(d,'Comet',13);gem(d,'Efficiency II')
 for c in x.findall('Config/ConfigSet'):
  for e in list(c):
   if not e.get('name','').startswith('quest'):c.remove(e)
 (out/(n+'.xml')).write_bytes(E.tostring(x))
