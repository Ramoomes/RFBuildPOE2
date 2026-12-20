#!/usr/bin/env python3
"""Early fast-clear controls. Uses the observed published glove or documented ordinary rolls."""
import argparse,copy,json
from pathlib import Path
from xml.etree import ElementTree as E
p=argparse.ArgumentParser(description=__doc__)
for a in ('public_v28','pohx','out'):p.add_argument(a,type=Path)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
def slot(root,key):
    i=root.find(f'Items/ItemSet/Slot[@name="{key}"]').get('itemId')
    return root.find(f'Items/Item[@id="{i}"]')
donor=slot(E.parse(a.pohx),'Gloves').text
assert 'Candlemaker' in donor and 'Flammability Magnitude is doubled' in donor
rows=[]
for stage,file in ((35,'Act3_TimeOfNeed_L35'),(40,'Act3_TimeOfNeed_Withering_L40')):
    root=E.parse(a.public_v28/'PoB'/f'{file}.xml').getroot()
    for mode in ('Original','PohxOriginalRoll','CurrentLowCold','CurrentColdRune','CurrentResistSwap'):
        q=copy.deepcopy(root)
        if mode!='Original':
            g=slot(q,'Gloves')
            if mode=='PohxOriginalRoll':
                g.text=donor
            else:
                ch=('Sockets: S\nRune: Greater Glacial Rune\n' if mode in ('CurrentColdRune','CurrentResistSwap') else '')
                rn=('{enchant}{rune}+18% to Cold Resistance\n' if ch else '')
                g.text=f'''\nRarity: UNIQUE
Candlemaker
Sombre Gloves
Item Level: {stage}
{ch}Implicits: {2 if rn else 1}
{rn}Grants Skill: Level 1 Candlemaker's Incinerate
50% increased Energy Shield
30% increased Fire Damage
20% reduced Cold Damage
+40% to Fire Resistance
-10% to Cold Resistance
Flammability Magnitude is doubled
'''
                if mode=='CurrentResistSwap':
                    s=slot(q,'Ring 1');a0=slot(q,'Belt');b=slot(q,'Boots')
                    s.text=s.text.replace('+20% to Fire Resistance','+20% to Cold Resistance')
                    # Replace a different suffix, never add another prefix/suffix.
                    a0.text=a0.text.replace('+20% to Fire Resistance','+20% to Lightning Resistance')
        s=q.find('Skills/SkillSet')
        g=next(e for e in s if e.tag=='Skill' and e.find('Gem') is not None and e.find('Gem').get('nameSpec')=='Radiance')
        s.remove(g);s.insert(0,g);q.find('Build').set('mainSocketGroup','1')
        key=f'Act{stage}_{mode}'
        for path in ('Tree/Spec','Items/ItemSet','Skills/SkillSet','Config/ConfigSet'):q.find(path).set('title',key)
        q.find('Notes').text='Campaign v2.9 A/B. Compare Cold/Lightning/Chaos caps, first-Ignite scenario and hit-based boss side skill separately. No price or live cadence confirmed.'
        pth=a.out/(key+'.xml');pth.write_bytes(E.tostring(q,encoding='utf-8',xml_declaration=True))
        rows.append({'id':key,'stage':stage,'changes':mode})
(a.out/'manifest.json').write_text(json.dumps(rows,indent=2)+'\n')
