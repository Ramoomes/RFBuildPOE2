#!/usr/bin/env python3
"""Validate complete staged requirements and executable-vs-text skill separations."""
from pathlib import Path
from xml.etree import ElementTree as E
import argparse,base64,csv,hashlib,json,zlib
p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('prior',type=Path);a=p.parse_args()
R=a.folder
meta=json.loads((R/'Personal_Index.json').read_text())
assert sorted(x['level'] for x in meta)==sorted([*range(5,101,5),16])
def read(f):
 z={}
 for l in f.read_text().splitlines():
  if l.startswith('OWNER30\t'):
   x=json.loads(l.split('\t',1)[1]);assert x['id'] not in z;z[x['id']]=x
 return z
s,d=(read(R/f'Native_{k}.log') for k in ('engine','dev'))
assert set(s)==set(d)=={v['id'] for v in meta}
def cn(x):
 if isinstance(x,dict):return {k:sorted((cn(i) for i in v),key=lambda x:json.dumps(x,sort_keys=True)) if k=='inventory_slots' else cn(v) for k,v in x.items()}
 if isinstance(x,list):return [cn(v) for v in x]
 return x
rows=[]
now=0;ft=0
for m in meta:
 id=m['id']
 raw=(R/(id+'.xml')).read_bytes()
 z=E.fromstring(raw)
 assert hashlib.sha256(raw).hexdigest()==m['sha256']
 q=(R/(id+'.pob.txt')).read_bytes().strip()
 assert zlib.decompress(base64.urlsafe_b64decode(q+b'='*(-len(q)%4)))==raw
 old=E.parse(a.prior/m['source']).find('Tree/Spec')
 cur=z.find('Tree/Spec')
 for key in ('nodes','ascendClassId','classId'):assert cur.get(key)==old.get(key),(id,key)
 assert cur.attrib.keys()==old.attrib.keys()
 y=s[id];w=d[id]
 assert all(y[k]==w[k] for k in y if k!='static'),(id,[k for k in y if y[k]!=w[k]])
 assert y['l']==m['level'] and y['free']>=0,(id,y['free'])
 assert all(a>=b for a,b in zip(y['attr'],y['req'])),(id,y['attr'],y['req'])
 assert y['plan']['has_guide'] and y['plan']['disconnected']==0 and y['plan']['unknownPassive']==[] and y['plan']['unknownSkill']==[],(id,y['plan'])
 assert y['future_groups']==len(m['future'])
 assert all(t['allowed'] for t in y['static']), (id,[t for t in y['static'] if not t['allowed']])
 assert [g.get('enabled') for g in z.findall('Skills/SkillSet[@id="2"]/Skill')]==['false']*y['future_groups']
 for sid,n,ss in m['now']:
  a0=y['active'].get(sid)
  assert a0 and set(ss)<=set(a0['links']),(id,sid,ss,a0)
  now+=len(ss)
 ft+=len(y['static'])
 build_names=[(R/f'Plan_{k}'/(id+'.build')).read_text() for k in ('engine','dev')]
 raw0,raw1=map(json.loads,build_names)
 assert cn(raw0)==cn(raw1),(id,[k for k in raw0 if cn(raw0[k])!=cn(raw1.get(k))])
 assert raw0['description']==z.find('Notes').text,(id,len(raw0['description']),len(z.find('Notes').text))
 assert 'БУДУЩИЕ' in raw0['description'] and 'СЛЕДУЮЩИЙ ШАГ' in raw0['description']
 assert not any(not q.get('id') or q['id'] in ('Metadata/Items/Gems/SkillGemRadiance','Metadata/Items/Gems/SkillGemSolarOrb') for q in raw0['skills'])
 cc=[s for s in z.findall('Items/ItemSet/Slot') if (s.get('name') or '').startswith('Charm ') and int(s.get('itemId','0'))>0]
 assert len(cc)<=y['charmLimit'],(id,len(cc),y['charmLimit'])
 rows.append(dict(stage=id,level=m['level'],tree_anchor=m['tree_anchor'],native_attr='/'.join(map(str,y['attr'])),
     native_min='/'.join(map(str,y['req'])),spirit_total=y['spirit'],spirit_reserved=y['reserved'],
     spirit_free=y['free'],charm_slots=y['charmLimit'],charm_items=len(cc),
     active_supports=sum(len(t[2]) for t in m['now']),disabled_future_groups=y['future_groups'],
     exact_original_tree=True,engine_dev_equal=True,planner_notes_exact=True,game_client=False,sha256=m['sha256']))
with (R/'Personal_Readback.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
proof=dict(per_five_presets=20,bonus_transition_L16=True,total=len(rows),active_links_native_checked=now,
     future_links_static_checked=ft,exact_imports=len(rows),no_unresolved_or_disconnected_nodes=True,
     planner_desc_matches_notes=True,stable_dev_mechanics_and_semantic_planner=True,live_game_checked=False)
(R/'Personal_Proof.json').write_text(json.dumps(proof,indent=2)+'\n')
print(json.dumps(proof,indent=2))
