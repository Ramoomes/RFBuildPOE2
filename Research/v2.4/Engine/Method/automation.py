import xml.etree.ElementTree as E, pathlib,re,sys
P=pathlib.Path(sys.argv[1]);out=P.parent/'Automation';out.mkdir(exist_ok=True)
for kind in ['wand','wand-arsonist','mace','hammer']:
 x=E.parse(P/'D018.xml').getroot()
 if kind in ['mace','hammer']:
  w=x.find('Items/Item[@id="5"]')
  if kind=='mace':w.text="\nRarity: UNIQUE\nBrutus' Lead Sprinkler\nMorning Star\nItem Level: 84\nQuality: 20\nImplicits: 2\n{tags:skill}Grants Skill: Level 20 Molten Shower\n20% chance to Sunder Fully Broken Armour on hit\n{tags:skill}Hits with this Weapon have 5% chance to Trigger Molten Shower per 25 Strength\n{tags:physical_damage,damage,physical,attack}120% increased Physical Damage\n{tags:attack,speed}10% increased Attack Speed\n{tags:attribute}+25 to Strength\n5 to 10 Added Attack Fire Damage per 25 Strength\n"
  else:
   w.text="\nRarity: UNIQUE\nThe Hammer of Faith\nGiant Maul\nItem Level: 84\nQuality: 20\nImplicits: 0\n{tags:physical_damage,damage,physical,attack}350% increased Physical Damage\n{tags:attack,speed}10% reduced Attack Speed\n{tags:cold_resistance,elemental_resistance,fire_resistance,lightning_resistance,elemental,fire,cold,lightning,resistance}+10% to all Elemental Resistances\n{tags:resource,mana}50% increased Mana Regeneration Rate\nEvery 10 seconds, gain a random non-damaging Shrine buff for 20 seconds\n"
   x.find('Items/ItemSet/Slot[@name="Weapon 2"]').set('itemId','0')
 if kind=='wand-arsonist':
  ss=x.find('Skills/SkillSet')
  for g in ss.findall('Skill'):
   if any(a.get('nameSpec')=='Withering Presence' for a in g):g.set('enabled','false')
  g=E.SubElement(ss,'Skill',dict(enabled='true',mainActiveSkill='1',set1='true',set2='true',set3='true',includeInFullDPS='false'))
  E.SubElement(g,'Gem',dict(nameSpec='Skeletal Arsonist',gemId='Metadata/Items/Gems/SkillGemSkeletalArsonist',skillId='SummonSkeletalArsonistsPlayer',level='13',quality='0',enabled='true',count='1'))
 (out/(kind+'.xml')).write_bytes(E.tostring(x))
