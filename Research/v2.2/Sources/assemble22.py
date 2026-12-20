"""Append native fixtures; preserve old presets and bytes of all delivered v2.1 files under named aliases."""
from pathlib import Path
from copy import deepcopy
import xml.etree.ElementTree as E
import base64,zlib,json,csv,hashlib,sys,zipfile,shutil
R=Path(sys.argv[1]); P=R/'deliver'; OLD=R/'prior'; W=R/'root'
P.mkdir(exist_ok=True)
for src in OLD.iterdir():
 dst=P/({'README.md':'README_v2.1.md','SHA256SUMS.txt':'SHA256SUMS_v2.1.txt'}.get(src.name,src.name))
 if not dst.exists():
  if src.is_dir():shutil.copytree(src,dst)
  else:shutil.copy2(src,dst)
(P/'Presets/v2.2').mkdir(parents=True,exist_ok=True)
(P/'verification/v2.2').mkdir(parents=True,exist_ok=True)
can=lambda e:E.canonicalize(xml_data=E.tostring(e,encoding='unicode'),strip_text=True)
sha=lambda x: hashlib.sha256(x).hexdigest()
tags={'Tree':('Spec','activeSpec'),'Items':('ItemSet','activeItemSet'),'Skills':('SkillSet','activeSkillSet'),'Config':('ConfigSet','activeConfigSet')}
xml=lambda r:E.tostring(r,encoding='utf-8',xml_declaration=True)
def code(x):return base64.urlsafe_b64encode(zlib.compress(x,9)).rstrip(b'=')+b'\n'
base=E.parse(OLD/'Kitava_RF_v2.1.xml').getroot(); master=deepcopy(base)
J=json.loads((W/'promote22.json').read_text())
assert J and len(set(x['id'] for x in J))==len(J)
oldn=len(base.findall('Tree/Spec'));assert oldn==156
records=[]
pool=master.find('Items');j=max(int(x.get('id')) for x in pool.findall('Item'))+1
for i,row in enumerate(J,oldn+1):
 key=row['id'];q=E.parse(R/row['path']).getroot()
 lv=int(q.find('Build').get('level')); title=f'{lv} | v2.2 • '+row['title']
 for section,(n,act) in tags.items():
  sets=q.findall(f'{section}/{n}');assert len(sets)==1,(key,section);sets[0].set('title',title)
 for el in q.find('Config/ConfigSet').iter():
  assert 'custom' not in (el.get('name')or '').lower() and el.tag not in ('CustomMod','CustomMods'),(key,'custom XML')
 itemmap={}
 for e in q.findall('Items/Item'):
  itemmap[e.get('id')]=str(j);d=deepcopy(e);d.set('id',str(j));pool.append(d);j+=1
 for section,(n,act) in tags.items():
  u=deepcopy(q.find(f'{section}/{n}'))
  if section!='Tree':u.set('id',str(i))
  for v in u.iter():
   for at in ('itemId','itemID'):
    if v.get(at) in itemmap:v.set(at,itemmap[v.get(at)])
   if (v.get('source') or '').startswith('Item:'):
    a,b,c=v.get('source').split(':',2);v.set('source',f'{a}:{itemmap[b]}:{c}')
  master.find(section).append(u)
 dest=P/'Presets/v2.2'/f'{key}.xml';x=xml(q);dest.write_bytes(x);dest.with_suffix('.pob.txt').write_bytes(code(x))
 records.append([i,key,lv,title,row['path'],sha(x),row['evidence']])
for s,(n,act) in tags.items():
 old=base.findall(f'{s}/{n}');u=master.findall(f'{s}/{n}')
 assert len(old)==oldn and len(u)==oldn+len(J)
 assert [can(x) for x in old]==[can(x) for x in u[:oldn]]
 assert master.find(s).get(act)==base.find(s).get(act)
b=base.findall('Items/Item')
assert len(b)==2192 and [can(x) for x in b]==[can(x) for x in master.findall('Items/Item')[:len(b)]]
assert can(base.find('Build'))==can(master.find('Build'))
master.find('Notes').text='Kitava RF v2.2. 156 старых Loadouts, все предметы и исходная REC v1.3 сохранены. По умолчанию L16. Новые Loadouts имеют префикс v2.2. Смотрите таблицу происхождения экипировки: расчётная возможность не равна доступности на рынке. DPS активного Ignite не равен устойчивому игровому DPS.'
new=xml(master)
(P/'Kitava_RF_v2.2.xml').write_bytes(new);(P/'Kitava_RF_v2.2_Import.txt').write_bytes(code(new))
assert zlib.decompress(base64.urlsafe_b64decode(code(new).strip()+b'='*((-len(code(new).strip()))%4)))==new
with (P/'preset_manifest_v2.2.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Loadout','ID','Level','Title','Research_Source','SHA256','Evidence']);w.writerows(records)
print('old loadouts:',oldn,'new total:',oldn+len(J),'pooled old:',len(b),'pooled new:',len(pool.findall('Item')),'master SHA256:',sha(new))
