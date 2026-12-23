"""Pack exactly one main per level, immutable v4.0 archive as history. New
active files copied from selected only after dual-engine/independent approval.
"""
from pathlib import Path,PurePosixPath
import csv,hashlib,json,sys,shutil,zipfile,zlib,base64,re
base,selection,project,out=map(Path,sys.argv[1:5]);dist=out.parent/'v41-delivery';assert not dist.exists();dist.mkdir()
def sha(b):return hashlib.sha256(b).hexdigest()
def copy(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
def write(name,rows):p=dist/name;p.parent.mkdir(parents=True,exist_ok=True);f=p.open('w',encoding='utf-8-sig',newline='');w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows);f.close()
copy(base.parent/'Kitava_RF_v4.0_full.zip',dist/'Historical/Kitava_RF_v4.0_full.zip');assert sha((dist/'Historical/Kitava_RF_v4.0_full.zip').read_bytes())=='3417d6946e8036757ebfe894d2cc46059dd2d77ce3f1c05deef1d3a4d2816486'
rows=list(csv.DictReader((base/'Human_Edition/INDEX.csv').open(encoding='utf-8-sig')));manifest=[];new=0;main={};seen=set()
for r in rows:
 lv=int(r['level']);n=f'Kitava-v41-L{lv:03}';p=selection/(n+'.xml')
 if r['type']=='Основной' and p.exists():
  new+=1;sources=[p,p.with_suffix('.pob.txt'),p.with_suffix('.build')];dest=['PoB_Practical/v4.1/'+sources[0].name,'PoB_Practical/v4.1/'+sources[1].name,'Planner_Install/'+sources[2].name]
 else:
  dest=[r[k] for k in ('xml','code','planner')];sources=[base/x for x in dest];assert all(sha(src.read_bytes())==r[k+'_sha256'] for k,src in zip(('xml','code','planner'),sources))
 for k,s,d in zip(('xml','code','planner'),sources,dest):copy(s,dist/d);r[k]=d;r[k+'_sha256']=sha(s.read_bytes())
 raw=sources[0].read_bytes();code=sources[1].read_bytes().strip();assert zlib.decompress(base64.urlsafe_b64decode(code+b'='*(-len(code)%4)))==raw
 j=json.loads(sources[2].read_text());nm=PurePosixPath(r['planner']).name;assert nm not in seen;seen.add(nm)
 if 'Основной' in j['name']:main[lv]=main.get(lv,0)+1
 manifest.append(dict(filename=nm,sha256=r['planner_sha256'],level=lv,branch=PurePosixPath(r['xml']).parts[1],name=j['name']))
assert len(main)==22 and all(x==1 for x in main.values()) and new==10 and len(rows)==45
write('Human_Edition/INDEX.csv',rows);write('Planner_Install/MANIFEST.csv',manifest)
for name in ('Install-Planner.ps1','install_planner.py','PLANNER_STYLE_STANDARD.md','Planner_Install/INSTALL_RU.md'):copy(base/name,dist/name)
copy(project/'START_RU.md',dist/'START_RU.md');copy(project/'СЕЙЧАС_148_SPIRIT.md',dist/'Human_Edition/СЕЙЧАС_148_SPIRIT.md')
for p in (project/'publication').rglob('*'):
 if p.is_file():copy(p,dist/'Research/v4.1'/p.relative_to(project/'publication'))
for p in (project/'private_evidence').rglob('*'):
 if p.is_file():copy(p,dist/'Private/Research/v4.1'/p.relative_to(project/'private_evidence'))
meta={'updated_main':new,'old_main_retained':22-new,'cards':len(rows),'main_levels':len(main),'alternatives':23,'exact_import_code_pairs':len(rows),'previous_archive_preserved':True,'game_client':False}
(dist/'QA_DELIVERY.json').write_text(json.dumps(meta,indent=2)+'\n');files={p.relative_to(dist).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in dist.rglob('*') if p.is_file()};(dist/'SHA256SUMS.json').write_text(json.dumps(files,ensure_ascii=False,indent=2)+'\n')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for p in sorted(dist.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(dist).as_posix())
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist())) and set(z.namelist())==set(files)|{'SHA256SUMS.json'}
 for n,m in files.items():b=z.read(n);assert len(b)==m['bytes'] and sha(b)==m['sha256'],n
print(json.dumps({**meta,'files':len(files),'bytes':out.stat().st_size,'sha256':sha(out.read_bytes())},indent=2))
