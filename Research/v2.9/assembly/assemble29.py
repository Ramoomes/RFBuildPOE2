#!/usr/bin/env python3
"""Append validated portable one-loadout fixtures to the existing v2.8 master."""
from pathlib import Path
from copy import deepcopy
import xml.etree.ElementTree as E
import base64, zlib, json, csv, hashlib, sys, zipfile
OLD=Path(sys.argv[1]); OUT=Path(sys.argv[2]); J=json.loads(Path(sys.argv[3]).read_text())
assert len(J)==len({r['id'] for r in J}) and J
OUT.mkdir(parents=True,exist_ok=True)
P=OUT/'Presets/v2.9'; P.mkdir(parents=True,exist_ok=True)
tagmap={'Tree':('Spec','activeSpec'),'Items':('ItemSet','activeItemSet'),'Skills':('SkillSet','activeSkillSet'),'Config':('ConfigSet','activeConfigSet')}
can=lambda e:E.canonicalize(xml_data=E.tostring(e,encoding='unicode'),strip_text=True)
sha=lambda x: hashlib.sha256(x).hexdigest()
serialize=lambda r:E.tostring(r,encoding='utf-8',xml_declaration=True)
def code(raw):
 txt=base64.urlsafe_b64encode(zlib.compress(raw,9)).rstrip(b'=')
 assert zlib.decompress(base64.urlsafe_b64decode(txt+b'='*(-len(txt)%4)))==raw
 return txt+b'\n'
base=E.parse(OLD/'Kitava_RF_v2.8.xml').getroot(); master=deepcopy(base)
oldn=len(base.findall('Tree/Spec')); assert oldn==244
olditems=base.findall('Items/Item'); pool=master.find('Items'); nxt=max(int(x.get('id')) for x in olditems)+1
def sig(e):
 return (e.tag,tuple(sorted((k,v) for k,v in e.attrib.items() if k!='id')),e.text,
         tuple(E.tostring(x,encoding='utf-8') for x in e))
used={sig(o):o.get('id') for o in olditems}
prior_titles={n.get('title') for n in base.findall('Tree/Spec')}
rows=[]
for i,row in enumerate(J,oldn+1):
 key=row['id']; path=Path(row['path']); raw=path.read_bytes()
 q=E.fromstring(raw); lv=int(q.find('Build').get('level'))
 title=f"{lv} | v2.9 • {row['title']}"
 assert title not in prior_titles;prior_titles.add(title)
 for section,(n,_) in tagmap.items(): assert len(q.findall(f'{section}/{n}'))==1,(key,section)
 assert int(q.find('Build').get('mainSocketGroup','1'))==1,(key,'Radiance must be default')
 for el in q.iter():
  assert el.tag.lower() not in {'spectrelist','custommod','custommods','calcsnapshot'},(key,el.tag)
  assert not ('custom' in (el.get('name') or '').lower() and (len(el.attrib)>1 or el.text)),(key,'custom name',el.attrib)
  assert not any(a.lower() in {'accountname','characterhash','accountid','sessionid'} for a in el.attrib),(key,'live identity')
 itemmap={}
 for e in q.findall('Items/Item'):
  signature=sig(e)
  if signature not in used:
   used[signature]=str(nxt); u=deepcopy(e);u.set('id',str(nxt));pool.append(u);nxt+=1
  itemmap[e.get('id')]=used[signature]
 for section,(n,_) in tagmap.items():
  u=deepcopy(q.find(f'{section}/{n}'));u.set('title',title)
  if section!='Tree':u.set('id',str(i))
  for v in u.iter():
   for at in ('itemId','itemID'):
    if v.get(at) in itemmap: v.set(at,itemmap[v.get(at)])
   if (v.get('source') or '').startswith('Item:'):
    a,b,c=v.get('source').split(':',2);v.set('source',f'{a}:{itemmap[b]}:{c}')
  master.find(section).append(u)
 dest=P/(key+'.xml');dest.write_bytes(raw);dest.with_suffix('.pob.txt').write_bytes(code(raw))
 rows.append([i,key,lv,title,path.name,sha(raw),row['evidence']])
assert [can(o) for o in olditems]==[can(o) for o in pool.findall('Item')[:len(olditems)]]
for s,(n,act) in tagmap.items():
 old=base.findall(f'{s}/{n}'); new=master.findall(f'{s}/{n}')
 assert len(old)==oldn and len(new)==oldn+len(J)
 assert [can(o) for o in old]==[can(o) for o in new[:oldn]]
 assert master.find(s).get(act)==base.find(s).get(act)
assert can(base.find('Build'))==can(master.find('Build'))
master.find('Notes').text='Kitava RF v2.9. 244 прежних Loadout и REC v1.3 сохранены; по умолчанию L16. Статус каждого нового пресета и условия расчёта указаны в manifest и отчёте; LAB/HOLD не список покупок. Числа активного Ignite не равны игровому устойчивому DPS. Исходная сборка владельца не включена.'
raw=serialize(master)
(OUT/'Kitava_RF_v2.9.xml').write_bytes(raw);(OUT/'Kitava_RF_v2.9_Import.txt').write_bytes(code(raw))
with (OUT/'preset_manifest_v2.9.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Loadout','ID','Level','Title','Source','SHA256','Evidence']);w.writerows(rows)
print(json.dumps({'old':oldn,'new':oldn+len(J),'old_items':len(olditems),'items':len(pool.findall('Item')),'sha256':sha(raw)}))
