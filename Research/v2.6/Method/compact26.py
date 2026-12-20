#!/usr/bin/env python3
"""Preserve every previous ZIP member byte-for-byte and give the next release a small trusted outer container."""
import argparse,hashlib,io,lzma,tarfile,zipfile,tempfile
from pathlib import Path,PurePosixPath
a=argparse.ArgumentParser();a.add_argument('old',type=Path);a.add_argument('stage',type=Path);a.add_argument('out',type=Path);a.add_argument('--cache',type=Path,required=True);args=a.parse_args()
H=lambda d:hashlib.sha256(d).hexdigest()
def safe(n):
 p=PurePosixPath(n);return not p.is_absolute() and all(i not in ('.','..') for i in p.parts) and '\\' not in n
assert args.old!=args.out
def add(t,n,b):
 assert safe(n);i=tarfile.TarInfo(n);i.size=len(b);i.mode=0o644;t.addfile(i,io.BytesIO(b))
histName='History/v2.5_exact_members.tar.xz'
grouped=[]
with zipfile.ZipFile(args.old) as old:
 names=sorted(n for n in old.namelist() if not n.endswith('/'))
 assert len(set(names))==len(names) and all(map(safe,names)) and old.testzip() is None
 direct=[n for n in names if n.startswith('Campaign-REC-v1.3/')]
 nested=[n for n in names if n not in direct]
 assert len([n for n in direct if n.endswith('.xml')])==16
 if not args.cache.exists():
  with tarfile.open(args.cache,'w:xz',preset=6) as t:
   for n in nested:add(t,n,old.read(n))
 with tarfile.open(args.cache,'r:xz') as t:
  assert t.getnames()==nested
  for m in t:
   assert t.extractfile(m).read()==old.read(m.name),m.name
 sums={}
 def put(z,n,b,c=zipfile.ZIP_DEFLATED):
  assert safe(n) and n not in sums,n
  q=zipfile.ZipInfo(n,(2026,12,20,18,0,0));q.external_attr=0o644<<16;q.compress_type=c
  z.writestr(q,b,compresslevel=9);sums[n]=H(b)
 with zipfile.ZipFile(args.out,'w') as z:
  for n in direct:put(z,n,old.read(n))
  put(z,histName,args.cache.read_bytes(),zipfile.ZIP_STORED)
  put(z,'History/v2.5_preservation.tsv',(''.join(f'{H(old.read(n))}\t{n}\t'+(n if n in direct else histName+'!'+n)+'\n' for n in names)).encode())
  for s in sorted(args.stage.rglob('*')):
   if s.is_file():put(z,s.relative_to(args.stage).as_posix(),s.read_bytes(),zipfile.ZIP_STORED if s.suffix=='.xz' else zipfile.ZIP_DEFLATED)
  put(z,'SHA256SUMS.txt',''.join(f'{h}  {n}\n' for n,h in sorted(sums.items())).encode())
with zipfile.ZipFile(args.out) as z:
 assert z.testzip() is None and all(H(z.read(n))==h for n,h in sums.items())
print(f'{len(direct)} direct; {len(nested)} exact prior subfiles; {len(sums)} entries; {args.out.stat().st_size} bytes; SHA256 {H(args.out.read_bytes())}')
