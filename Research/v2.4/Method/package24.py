#!/usr/bin/env python3
"""Place one reproducible release ZIP around new material and unaltered historical members."""
from pathlib import Path, PurePosixPath
import hashlib,io,lzma,sys,tarfile,tempfile,zipfile
oldfile,stage,dest=map(Path,sys.argv[1:4])
assert oldfile!=dest
H=lambda b:hashlib.sha256(b).hexdigest()
hist='History/v2.3_and_earlier_files.tar.xz'
aliases={'README.md':'History/README_v2.3.md','SHA256SUMS.txt':'History/SHA256SUMS_v2.3.txt'}
consolidate=('Research/v2.1/','Research/v2.2/','Research/v2.3/','Research/Global/','Previous_v1.9/','Competitors/','Market/')
def valid(n):
 p=PurePosixPath(n)
 return not p.is_absolute() and not {'..','.'}.intersection(p.parts) and not '\\' in n
def put(z,n,b,compact=True):
 assert valid(n) and n not in sums,n
 i=zipfile.ZipInfo(n,date_time=(2026,12,20,17,0,0));i.external_attr=0o644<<16
 i.compress_type=zipfile.ZIP_DEFLATED if compact else zipfile.ZIP_STORED
 z.writestr(i,b,compresslevel=9);sums[n]=H(b)
def addtar(t,n,b):
 i=tarfile.TarInfo(n);i.size=len(b);i.mode=0o644;t.addfile(i,io.BytesIO(b))
sums={}
with zipfile.ZipFile(oldfile) as old,tempfile.TemporaryDirectory() as d:
 base=Path(d); history=base/'old.tar.xz'; fixtures=base/'new.tar.xz'
 assert old.testzip() is None
 nested=[]; direct=[]; newnested=[]; newdirect=[]
 oldmembers=[i.filename for i in old.infolist() if not i.is_dir()]
 assert len(oldmembers)==len(set(oldmembers)) and all(valid(n) for n in oldmembers)
 with tarfile.open(history,'w:xz',preset=6) as t:
  for n in sorted(oldmembers):
   if n.startswith(consolidate):
    nested.append(n);addtar(t,n,old.read(n))
   else: direct.append(n)
 with tarfile.open(fixtures,'w:xz',preset=6) as t:
  for f in sorted(stage.rglob('*')):
   if not f.is_file():continue
   n=f.relative_to(stage).as_posix()
   if n=='SHA256SUMS.txt':continue
   if n.startswith('Evidence_Compact/'):
    newnested.append((n[17:],f));addtar(t,n[17:],f.read_bytes())
   else: newdirect.append((n,f))
 with zipfile.ZipFile(dest,'w') as z:
  for n in direct:put(z,aliases.get(n,n),old.read(n))
  put(z,hist,history.read_bytes(),False)
  put(z,'History/v2.3_preservation.tsv',(''.join(f'{H(old.read(n))}\t{n}\t'+(hist+'!' +n if n in nested else aliases.get(n,n))+'\n' for n in sorted(oldmembers))).encode())
  if newnested:put(z,'Evidence_v2.4.tar.xz',fixtures.read_bytes(),False)
  for n,f in newdirect:put(z,n,f.read_bytes())
  assert len(sums)==len(z.namelist())
  put(z,'SHA256SUMS.txt',(''.join(f'{sums[k]}  {k}\n' for k in sorted(sums))).encode())
 with zipfile.ZipFile(dest) as z:
  assert z.testzip() is None
  assert all(H(z.read(n))==h for n,h in sums.items())
  assert all(z.read(aliases.get(n,n))==old.read(n) for n in direct)
  with tarfile.open(fileobj=io.BytesIO(z.read(hist))) as t:
   assert sorted(t.getnames())==sorted(nested)
   for m in t: assert t.extractfile(m).read()==old.read(m.name),m.name
  if newnested:
   expected=dict(newnested)
   with tarfile.open(fileobj=io.BytesIO(z.read('Evidence_v2.4.tar.xz'))) as t:
    assert set(t.getnames())==set(expected)
    for m in t: assert t.extractfile(m).read()==expected[m.name].read_bytes(),m.name
  rec=[n for n in direct if n.startswith('Campaign-REC-v1.3/') and n.endswith('.xml')]
  assert len(rec)==16
  print('members',len(z.namelist()),'v2.3_direct',len(direct),'v2.3_nested',len(nested),'v2.4_evidence_nested',len(newnested),'REC_exact',len(rec))
print('bytes',dest.stat().st_size,'SHA256',H(dest.read_bytes()))
assert dest.stat().st_size<=20*1024*1024,'one ZIP exceeds delivery ceiling'
