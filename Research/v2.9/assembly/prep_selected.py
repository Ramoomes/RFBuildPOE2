#!/usr/bin/env python3
"""Normalize Radiance as the active skill without modifying gear or the original XML."""
import argparse,copy,csv,hashlib,json
from pathlib import Path
from xml.etree import ElementTree as E
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('selection',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
a.out.mkdir(exist_ok=True,parents=True)
rows=json.loads(a.selection.read_text())
known=set()
for r in rows:
    f=Path(r['path']);raw=f.read_bytes()
    assert r['id'] not in known
    known.add(r['id']);x=E.fromstring(raw)
    spec=x.find('Tree/Spec');build=x.find('Build')
    assert spec.get('classId')=='5' and spec.get('ascendClassId')=='3'
    assert build.get('ascendClassName') in (None,'','None','Smith of Kitava'),(r['id'],dict(build.attrib))
    build.set('ascendClassName','Smith of Kitava')
    s=x.find('Skills/SkillSet')
    rad=[g for g in s if g.tag=='Skill' and g.find('Gem') is not None and g.find('Gem').get('skillId')=='RadiancePlayer']
    assert len(rad)==1,(r['id'],len(rad))
    s.remove(rad[0]);s.insert(0,rad[0]);x.find('Build').set('mainSocketGroup','1')
    for node in x.findall('Config/ConfigSet'):
        # Never launder a synthetic mod as a natural fixture.
        for el in list(node):
            if el.tag.lower() in ('custommod','custommods'):raise ValueError((r['id'],el.tag))
            if 'custom' in (el.get('name') or '').lower():raise ValueError((r['id'],el.attrib))
    for path in ['Tree/Spec','Items/ItemSet','Skills/SkillSet','Config/ConfigSet']:
        x.find(path).set('title',r['title'])
    notes=x.find('Notes')
    if notes is None:notes=E.SubElement(x,'Notes')
    notes.text='Kitava RF v2.9 · '+r['evidence']+' · Цифры модели не являются результатом игрового теста.'
    r['source_basename']=f.name
    r['source_sha256']=hashlib.sha256(raw).hexdigest()
    r['source_path_internal']=str(f)
    target=a.out/(r['id']+'.xml')
    r['path']=str(target)
    target.write_bytes(E.tostring(x,encoding='utf-8',xml_declaration=True))
prep=a.out/'selection_prepared.json'
prep.write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n')
print('Prepared',len(rows),prep.name)
