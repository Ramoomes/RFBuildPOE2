#!/usr/bin/env python3
"""Merge only the two explicitly measured passive leaf/refunds with the white chest profile."""
import argparse
from pathlib import Path
from xml.etree import ElementTree as E
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('defense',type=Path);p.add_argument('fast',type=Path);p.add_argument('flam',type=Path);p.add_argument('out',type=Path)
a=p.parse_args();a.out.mkdir(exist_ok=True,parents=True)
def add(p,name):
    x=E.parse(a.defense).getroot();y=E.parse(p).getroot()
    xb=x.find('Tree/Spec');yb=y.find('Tree/Spec')
    s={int(i) for i in xb.get('nodes').split(',')}
    t={int(i) for i in yb.get('nodes').split(',')}
    leaf={58295,14654}; route={62310,36325} if name=='FAST' else {62310,9796}
    assert leaf <=s and not leaf&t and route<=t and not route&s
    xb.set('nodes',','.join(str(i) for i in sorted(s-leaf|route)))
    for old in xb.findall('URL'):xb.remove(old)
    k=f'Act3_White_KeepCoal_{name}_v29'
    for f in ('Tree/Spec','Items/ItemSet','Skills/SkillSet','Config/ConfigSet'):x.find(f).set('title',k)
    x.find('Notes').text='Four paid ascendancy points. Keeps Coal if already allocated, adds Tantalum + Molten through free Smith Masterwork. Two exact spare Int leaves exchanged only after confirming all current requirements. No real Ignite cadence or price proof.'
    s=x.find('Skills/SkillSet');g=next(v for v in s if v.tag=='Skill' and v.find('Gem') is not None and v.find('Gem').get('nameSpec')=='Radiance')
    s.remove(g);s.insert(0,g);x.find('Build').set('mainSocketGroup','1')
    (a.out/(k+'.xml')).write_bytes(E.tostring(x,encoding='utf-8',xml_declaration=True))
add(a.fast,'FAST');add(a.flam,'FLAM')
