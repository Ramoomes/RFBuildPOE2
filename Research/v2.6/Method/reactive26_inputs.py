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

for src in [p,p.with_name("K115.xml")]:
 for mode in ['short','long']:
  x=E.parse(src).getroot()
  item(x,7).text="""
Rarity: UNIQUE
Solerai's Radiance
Plate Belt
Item Level: 82
Implicits: 4
{corrupted}{tags:fire}+3% to Maximum Fire Resistance
+180 to Armour
Has 2 Charm Slots
Grants Skill: Level 20 Blazing Glare
{tags:elemental,fire}+48% to Fire Resistance
20% increased Light Radius
{tags:elemental,fire,ailment}Ignites you inflict on Blinded targets deal Damage 100% faster
Targets Blinded by you cannot inflict Damaging Ailments
Corrupted
"""
  for j in ([20,22] if src.stem=="M000" else [22,23]):
   z=item(x,j);assert '+10% to Lightning Resistance' in z.text
   z.text=z.text.replace('{corrupted}+10% to Lightning Resistance','{corrupted}+7% to Chaos Resistance')
  if mode=='long':
   for j in [19,20,22,23,24,30,31]:
    z=item(x,j);z.text=z.text.replace('Damaging Ailments deal damage 6% faster','9% increased Duration of Damaging Ailments on Enemies')
  g=group(x,'Belt',"Item:7:Solerai's Radiance, Plate Belt");gem(g,'Blazing Glare',20)
  for z in ('Elemental Focus','Controlled Destruction','Cooldown Recovery II','Magnified Area II'):gem(g,z)
  for c in x.findall('Config/ConfigSet'):
   for e in list(c):
    if not e.get('name','').startswith('quest'):c.remove(e)
  for t in x.findall('.//*[@title]'):t.set('title',src.stem+' reactive '+mode)
  (out/(src.stem+'_reactive_'+mode+'.xml')).write_bytes(E.tostring(x))
