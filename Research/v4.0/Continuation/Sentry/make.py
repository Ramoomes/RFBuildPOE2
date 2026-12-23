"""Make isolated public-input research fixtures; never a player's own build."""
from pathlib import Path
import json,hashlib,xml.etree.ElementTree as E,sys
out=Path(__file__).resolve().parent; repo=Path(sys.argv[1]).resolve()
(out/'fixtures').mkdir(exist_ok=True)
inputs={'campaign':repo/'Public/PoB/L040.xml','lab':repo/'Research/v3.2/Architectures/Finalists/PoB/MP_S_M7.xml'}
sentry='''Rarity: UNIQUE
The Sentry
Gothic Quarterstaff
Item Level: 40
Sockets: S
Rune: Desert Rune
Implicits: 1
{enchant}{rune}Adds 7 to 11 Fire Damage
No Physical Damage
Adds 25 to 40 Fire Damage
+20% to Fire Resistance
100% increased Flammability Magnitude
30% increased Light Radius
Ignites you inflict deal Damage 10% faster per Ignite you have inflicted Recently, up to a maximum of 200%'''
for label,base in inputs.items():
 for weapon in ('control','sentry'):
  t=E.parse(base)
  if weapon=='sentry':
   n=t.find('.//Items/Item[@id="5"]'); n.text='\n'+sentry+'\n';n.attrib={'id':'5'}
   n=t.find('.//Items/ItemSet/Slot[@name="Weapon 2"]')
   if n is not None:n.set('itemId','0')
  g=t.find('Skills/SkillSet')
  x=E.SubElement(g,'Skill',dict(label='Optional manually used pack warcry',mainActiveSkill='1',enabled='true',set1='true',set2='true',set3='true'))
  E.SubElement(x,'Gem',dict(nameSpec='Whispers of the Damned',gemId='Metadata/Items/Gems/SkillGemWhispersOfTheDamned',skillId='WhispersOfTheDamnedPlayer',variantId='WhispersOfTheDamned',level='5',quality='0',enabled='true',enableGlobal1='true',enableGlobal2='true'))
  t.write(out/'fixtures'/(label+'_'+weapon+'.xml'),encoding='utf-8')
(out/'source-hashes.json').write_text(json.dumps({p.relative_to(repo).as_posix():hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs.values()},indent=2))
