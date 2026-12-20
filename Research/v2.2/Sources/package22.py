"""Verify prior bytes and native planner members, then seal one reproducible whole-project archive."""
from pathlib import Path
import hashlib,sys,zipfile,json,os,time
R=Path(sys.argv[1]);C=Path(sys.argv[2]);P=R/'deliver';PR=R/'prior';PLAN=R/'planner'
def digest(b):return hashlib.sha256(b).hexdigest()
def fs(p):return digest(p.read_bytes())
parts={'README.md':'README_v2.1.md','SHA256SUMS.txt':'SHA256SUMS_v2.1.txt'}
def zipadd(z,p,n):
 i=zipfile.ZipInfo(n,(2026,12,20,14,0,0));i.create_system=3;i.external_attr=0o100644<<16
 z.writestr(i,p if isinstance(p,bytes) else p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
oldplan=PR/'Kitava_RF_v2.1_Build_Planner.zip'
pp=P/'Kitava_RF_v2.2_Build_Planner.zip'
newfiles=sorted(PLAN.rglob('*.build')); assert newfiles
with zipfile.ZipFile(oldplan) as a,zipfile.ZipFile(pp,'w') as b:
 assert a.testzip() is None
 for i in a.infolist():zipadd(b,a.read(i),i.filename)
 for f in newfiles:
  j=json.loads(f.read_bytes())
  assert j.get('passives') and j.get('skills') and j.get('inventory_slots'),f
  zipadd(b,f,str(f.relative_to(PLAN)))
with zipfile.ZipFile(oldplan) as a,zipfile.ZipFile(pp) as b:
 assert b.testzip() is None
 assert all(a.read(n)==b.read(n) and a.getinfo(n).CRC==b.getinfo(n).CRC for n in a.namelist())
 old_build=sum(n.endswith('.build') for n in a.namelist())
 new_build=sum(n.endswith('.build') for n in b.namelist())
 old_set=set(a.namelist());assert len(b.namelist())==len(old_set)+len(newfiles)
previous=[]
for f in PR.rglob('*'):
 if f.is_file():
  n=str(f.relative_to(PR));dest=P/parts.get(n,n)
  h=fs(f);assert dest.is_file() and fs(dest)==h,(f,dest)
  previous.append(n)
rec={str(f.relative_to(PR)):fs(f) for f in sorted((PR/'Campaign-REC-v1.3').glob('*.xml'))}
assert len(rec)==16
v=P/'verification/v2.2'
res=dict(previous_file_count=len(previous),renamed_checkpoint_files=parts,exact_REC=rec,old_planner_builds=old_build,new_planner_total=new_build,
 hashes={n:fs(P/n) for n in ('Kitava_RF_v2.2.xml','Kitava_RF_v2.2_Import.txt','Kitava_RF_v2.2_Build_Planner.zip')},new_native_QA_logs=[f.name for f in sorted(v.glob('*.log'))])
(v/'Preservation.json').write_text(json.dumps(res,ensure_ascii=False,indent=2)+'\n')
fs0=sorted(f for f in P.rglob('*') if f.is_file() and str(f.relative_to(P))!='SHA256SUMS.txt')
manifest=[(f,fs(f),str(f.relative_to(P))) for f in fs0]
(P/'SHA256SUMS.txt').write_text(''.join(f'{h}  {n}\n' for f,h,n in manifest))
with zipfile.ZipFile(C,'w') as z:
 for f,h,n in manifest:zipadd(z,f,n)
 zipadd(z,P/'SHA256SUMS.txt','SHA256SUMS.txt')
with zipfile.ZipFile(C) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(manifest)+1 and len(set(z.namelist()))==len(z.namelist())
 for _,h,n in manifest:assert digest(z.read(n))==h,n
print(res);print('ZIP',C.name,C.stat().st_size,fs(C),len(manifest)+1)
