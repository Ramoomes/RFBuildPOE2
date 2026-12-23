"""Single full delivery, one adaptive primary profile per 22 stages, previous full
archive preserved byte-for-byte. Everything inside the new archive is one edition.
"""
import csv,hashlib,json,sys,shutil,zipfile,zlib,base64,re
from pathlib import Path
from xml.etree import ElementTree as E
old,project,out=map(Path,sys.argv[1:4]);dist=out.parent/'v42-delivery';assert not dist.exists();dist.mkdir()
def sha(x):return hashlib.sha256(x).hexdigest()
def copy(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
def table(dest,rows):dest.parent.mkdir(parents=True,exist_ok=True);f=dest.open('w',newline='',encoding='utf-8-sig');w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows);f.close()
oldzip=old.parent/'Kitava_RF_v4.1_full.zip';assert sha(oldzip.read_bytes())=='a4b132f7b9ad44e6907797e60faadfa8657ada1652ccadd36ae46ecfff758eae';copy(oldzip,dist/'Historical/Kitava_RF_v4.1_full.zip')
rows=[];manifest=[];seen=set()
for p in sorted((project/'Selected').glob('Kitava-v42-L*.xml')):
 lv=int(E.parse(p).getroot().find('Build').get('level'));assert lv not in seen;seen.add(lv);b=p.with_suffix('.build');c=p.with_suffix('.pob.txt');raw=p.read_bytes();code=c.read_bytes().strip();assert zlib.decompress(base64.urlsafe_b64decode(code+b'='*(-len(code)%4)))==raw
 j=json.loads(b.read_text());assert j['name'].count('Основной')==1 and len(j['description'])<=450
 r={'level':lv,'type':'Основной'}
 for kind,src,rel in [('xml',p,'PoB/'+p.name),('code',c,'PoB/'+c.name),('planner',b,'Planner_Install/'+b.name)]:copy(src,dist/rel);r[kind]=rel;r[kind+'_sha256']=sha(src.read_bytes())
 rows.append(r);manifest.append({'filename':b.name,'sha256':r['planner_sha256'],'level':lv,'branch':'Adaptive','name':j['name']})
assert len(rows)==22 and seen==set(range(5,101,5))|{1,16};table(dist/'Human_Edition/INDEX.csv',rows);table(dist/'Planner_Install/MANIFEST.csv',manifest)
for name in ('Install-Planner.ps1','install_planner.py','PLANNER_STYLE_STANDARD.md','Planner_Install/INSTALL_RU.md'):copy(old/name,dist/name)
for name in ('START_RU.md','Адаптация.html','ПРИМЕР_L61.md'):copy(project/name,dist/name)
for p in (project/'Publication').rglob('*'):
 if p.is_file():copy(p,dist/'Research/v4.2'/p.relative_to(project/'Publication'))
for p in (project/'Full_Evidence').rglob('*'):
 if p.is_file():copy(p,dist/'Research/v4.2'/p.relative_to(project/'Full_Evidence'))
copy(project/'Selected/Skills.csv',dist/'Human_Edition/Skills.csv');copy(project/'Selected/stage_manifest.json',dist/'Research/v4.2/Stage_manifest.json')
meta={'primary_cards':len(rows),'levels':sorted(seen),'exact_codes':len(rows),'historical_archive_hash':sha(oldzip.read_bytes()),'single_edition':True,'client_tested':False};(dist/'QA_DELIVERY.json').write_text(json.dumps(meta,indent=2)+'\n')
files={p.relative_to(dist).as_posix():{'bytes':p.stat().st_size,'sha256':sha(p.read_bytes())} for p in dist.rglob('*') if p.is_file()};(dist/'SHA256SUMS.json').write_text(json.dumps(files,ensure_ascii=False,indent=2)+'\n')
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=8) as z:
 for p in sorted(dist.rglob('*')):
  if p.is_file():z.write(p,p.relative_to(dist).as_posix())
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist())) and set(z.namelist())==set(files)|{'SHA256SUMS.json'}
 for n,m in files.items():b=z.read(n);assert len(b)==m['bytes'] and sha(b)==m['sha256'],n
print(json.dumps({**meta,'files':len(files),'bytes':out.stat().st_size,'sha256':sha(out.read_bytes())},indent=2))
