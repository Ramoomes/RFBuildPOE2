"""v2.4: cross-slot constrained search starting from published v2.3. No custom mods."""
from pathlib import Path
import xml.etree.ElementTree as E, re,itertools,hashlib,json,sys
base=Path(sys.argv[1]); dst=Path(sys.argv[2]);dst.mkdir(exist_ok=True,parents=True); manifest=[];seen=set()
def it(x,k):return x.find(f"Items/Item[@id='{k}']")
def read(k):return E.parse(base/(k+'.xml')).getroot()
def swap(x,y,k):it(x,k).text=it(y,k).text
def setbody(x,body,core):
 old=it(x,1);t=old.text
 if body=='same' and core=='default':return
 if body=='same':
  if 'Cloak of Flame' not in t:raise ValueError()
  if core=='vigour':t=t.replace("Rune: The Greatwolf's Rune of Willpower","Rune: Emergent Vigour").replace('15% of Damage is taken from Mana before Life','Gain Maximum Energy Shield equal to 50% of total\nStrength Requirements of Equipped Armour Items')
  if core=='vitality':t=t.replace("Rune: The Greatwolf's Rune of Willpower","Rune: Atziri's Soul Core of Vitality").replace('15% of Damage is taken from Mana before Life','1% increased Maximum Life for each Corrupted Item Equipped\n{enchant}{rune}Corrupting will always result in change').replace('Implicits: 3','Implicits: 4')
  old.text=t;return
 ismor=body.startswith('mor');nx=4 if ismor else 2
 mods=[("The Greatwolf's Rune of Willpower",'15% of Damage is taken from Mana before Life'),("Tecrod's Gaze",'Regenerate 1.5% of maximum Life per second')]
 if ismor:mods.extend([('Emergent Vigour','Gain Maximum Energy Shield equal to 50% of total\nStrength Requirements of Equipped Armour Items'),("Soul Core of Jiquani",'5% increased maximum Life')])
 name,bs,eq={'morLD':('Morior Invictus','Grand Regalia','{tags:defences,armour,evasion,energy_shield}400% increased Armour, Evasion and Energy Shield\n+60 to maximum Life per Socket filled\n12% increased Global Armour, Evasion and Energy Shield per Socket filled'),'morLR':('Morior Invictus','Grand Regalia','{tags:defences,armour,evasion,energy_shield}400% increased Armour, Evasion and Energy Shield\n+60 to maximum Life per Socket filled\n12 Life Regeneration per second per Socket filled'),'coil':('Lightning Coil','Ancestral Mail','{tags:defences,armour,evasion}120% increased Armour and Evasion\n{tags:resource,life}+100 to maximum Life\n{tags:attribute}+30 to Dexterity\n{tags:elemental_resistance,lightning_resistance,elemental,lightning,resistance}-30% to Lightning Resistance\n{tags:physical,elemental,lightning}50% of Physical damage from Hits taken as Lightning damage'),'loyal':('Skin of the Loyal','Garment','{tags:cold_resistance,elemental_resistance,fire_resistance,lightning_resistance,elemental,fire,cold,lightning,resistance}+40% to all Elemental Resistances\nElemental Ailment Threshold is increased by Uncapped Chaos Resistance\nArmour is increased by Uncapped Fire Resistance\nEnergy Shield is increased by Uncapped Cold Resistance\nEvasion Rating is increased by Uncapped Lightning Resistance')}[body]
 if body=='loyal':mods=[];nx=0 # no sockets assumed on the Garment
 old.text='\nRarity: UNIQUE\n'+name+'\n'+bs+'\nItem Level: 86\nQuality: 20\n'+('Sockets: '+' '.join(['S']*nx)+'\n' if nx else '')+''.join('Rune: '+k+'\n' for k,_ in mods)+'Implicits: '+str(len(mods)+int(body=='coil'))+'\n'+''.join('{enchant}{rune}'+v+'\n' for _,v in mods)+('Grants Skill: Level 20 Valako\'s Charge\n' if body=='coil' else '')+eq+'\n'
def modaff(x,l,m,g):
 it(x,18).text=re.sub(r'Grants Lesser \w+ Affinity','Grants Lesser '+l+' Affinity',it(x,18).text)
 it(x,18).text=re.sub(r'Grants Moderate \w+ Affinity','Grants Moderate '+m+' Affinity',it(x,18).text)
 it(x,18).text=re.sub(r'Grants Greater \w+ Affinity','Grants Greater '+g+' Affinity',it(x,18).text)
def add(x,n,d):
 raw=E.tostring(x);h=hashlib.sha256(raw).hexdigest()
 if h in seen:return
 seen.add(h);id=n+f'{len(manifest):03d}';(dst/(id+'.xml')).write_bytes(raw);manifest.append(dict(id=id,sha256=h,**d))
def complete(d):
 x=read(d['source']);setbody(x,d.get('body','same'),d.get('augment','default'))
 a=d.get('aff',['Molten','Scorching','Molten']);modaff(x,*a)
 if d.get('perfect'):
  w=it(x,5);w.text=re.sub(r'Unique ID: .*?\n','',w.text.replace('Greater Desert Rune','Perfect Desert Rune').replace('192% of Damage','216% of Damage').replace('360% increased Ignite','480% increased Ignite'))
 if d.get('war'):it(x,15).text=it(x,15).text.replace('60% increased Armour from Equipped Body Armour','+1% to all Maximum Elemental Resistances')
 if d.get('comp')=='chaos':
  # Replace cold/lightning resistance suffix on boots with tagged chaos resistance only when not already present; otherwise use a matching genuine chaos resistance in another eligible rare (gloves).
  pass
 if 'body' in d and d['body']!='same' and 'Body Armour Jewel Socket' in E.tostring(x.find('Items/ItemSet')).decode():
  for s in list(x.find('Items/ItemSet')):
   if s.get('name','').startswith('Body Armour Jewel Socket'):x.find('Items/ItemSet').remove(s)
 return x
for src in ['T006','T018','Q048','S024','T038','T046']:
 for a in [('Molten','Scorching','Molten'),('Molten','Scorching','Entropy'),('Vitae','Scorching','Molten'),('Molten','Vitae','Molten'),('Molten','Scorching','Vitae'),('Vitae','Scorching','Entropy'),('Molten','Scorching','Anima'),('Molten','Scorching','Aegis'),('Wasting','Scorching','Molten'),('Resilience','Vitae','Molten'),('Vitae','Vitae','Molten')]:
  d=dict(source=src,aff=a,perfect=True);add(complete(d),'A',d)
for src in ['S024','T038','T046','Q048']:
 for body in ['same','morLD','morLR','coil','loyal']:
  for core in (['vigour','vitality'] if body=='same' else ['default']):
   for a in [('Molten','Scorching','Molten'),('Molten','Vitae','Molten')]:
    d=dict(source=src,body=body,augment=core,aff=a,perfect=True,war=False);add(complete(d),'B',d)
(dst.parent/'Method/wave1.json').write_text(json.dumps(manifest,indent=1))
print(len(manifest))
