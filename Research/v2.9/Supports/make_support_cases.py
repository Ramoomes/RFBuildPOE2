#!/usr/bin/env python3
"""Isolate tier substitution and strong short-contact trade-offs on a single deep control."""
import argparse,copy,csv,json,re
from pathlib import Path
from xml.etree import ElementTree as E
CASES={
'Base':{},
'LesserIgnite':{'Ignite III':'Ignite I'},
'MiddleIgnite':{'Ignite III':'Ignite II'},
'WideBudget':{'Magnified Area II':'Magnified Area I','Ignite III':'Ignite II'},
'Sear3':{'Scouring Flame':'Searing Flame III'},
'Sear2':{'Scouring Flame':'Searing Flame II'},
'Sear1':{'Scouring Flame':'Searing Flame I'},
'FireFront':{'Scouring Flame':'Fire Attunement'},
'Long1':{'Swift Affliction II':'Eternal Flame I'},
'Long2':{'Swift Affliction II':'Eternal Flame II'},
'Spread':{'Swift Affliction II':'Wildfire'},
'FieryDeath':{'Swift Affliction II':'Fiery Death'},
'LessEarlyAttr':{'Swift Affliction II':'Eternal Flame I','Fire Mastery':'Fire Attunement'},
'Sear3Long2':{'Scouring Flame':'Searing Flame III','Swift Affliction II':'Eternal Flame II'},
'Sear3Ignite1':{'Scouring Flame':'Searing Flame III','Ignite III':'Ignite I'},
'Sear3Ignite2':{'Scouring Flame':'Searing Flame III','Ignite III':'Ignite II'},
'Sear3Spread':{'Scouring Flame':'Searing Flame III','Swift Affliction II':'Wildfire'},
'IgniteOffOnly':{'Ignite III':None},
}
p=argparse.ArgumentParser(description=__doc__)
for x in ['engine','xml','out']:p.add_argument(x,type=Path)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
text=(a.engine/'src/Data/Gems.lua').read_text()
names={v for r in CASES.values() for v in (*r.keys(),*r.values()) if v}
G={}
for key,block in re.findall(r'\["(Metadata/Items/Gem[^"]+)"\] = \{\n(.*?)\n\t\},',text,re.S):
    v=dict(re.findall(r'\b(name|grantedEffectId|variantId|gemType) = "([^"]+)"',block))
    if v.get('name') not in names or v.get('gemType')!='Support':continue
    if v['name'] in G:raise ValueError(('ambiguous',v['name']))
    r=[int(re.search(rf'\b{field} = (\d+)',block)[1]) for field in ('Tier','reqStr','reqDex','reqInt')]
    attr=['STR','DEX','INT'][r[1:].index(max(r[1:]))] if max(r[1:]) else '-'
    G[v['name']]=dict(nameSpec=v['name'],gemId=key,skillId=v['grantedEffectId'],variantId=v['variantId'],level='1',quality='0',enabled='true',enableGlobal1='true',enableGlobal2='true'),r[0],attr
assert names==set(G),(names-set(G))
base=E.parse(a.xml).getroot();rows=[]
for n,changes in CASES.items():
    q=copy.deepcopy(base);g=q.find('Skills/SkillSet/Skill')
    assert g.find('Gem').get('nameSpec')=='Radiance'
    for i,o in reversed(list(enumerate(g))):
        if o.get('nameSpec') not in changes:continue
        new=changes[o.get('nameSpec')];g.remove(o)
        if new:g.insert(i,E.Element('Gem',G[new][0]))
    gnames=[n.get('nameSpec') for n in list(g)[1:]]
    assert len(gnames)==len(set(gnames))
    f=a.out/('Support29_'+n+'.xml');f.write_bytes(E.tostring(q,encoding='utf-8',xml_declaration=True))
    rows.append({'id':f.stem,'applied_requests':gnames,'swap':changes})
(a.out/'support_cases.json').write_text(json.dumps(rows,indent=2)+'\n')
with (a.out/'support_requirements.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['support','uncut_tier','attribute_budget_per_support','PoB_skill_id','data_id'])
    for n,(g,t,attr) in sorted(G.items()):w.writerow([n,t,'+5 '+attr,g['skillId'],g['gemId']])
