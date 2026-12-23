#!/usr/bin/env python3
"""Archive consistency checks; no game/GUI assertions."""
import base64,hashlib,io,json,re,sys,tarfile,zipfile,zlib
from pathlib import PurePosixPath
p,prev=sys.argv[1:3];H=lambda b:hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(p) as z,zipfile.ZipFile(prev) as o:
 assert not z.testzip() and not o.testzip()
 names=z.namelist(); assert len(names)==len(set(names))
 manifest=dict(line.split('  ',1)[::-1] for line in z.read('SHA256SUMS.txt').decode().splitlines())
 assert set(manifest)==set(names)-{'SHA256SUMS.txt'}
 assert all(H(z.read(n))==h for n,h in manifest.items())
 oldmap={};inner={}
 with tarfile.open(fileobj=io.BytesIO(z.read('History/v2.3_and_earlier_files.tar.xz'))) as t:
  for f in t:
   assert f.isfile() and f.name not in inner;inner[f.name]=H(t.extractfile(f).read())
 for line in z.read('History/v2.3_preservation.tsv').decode().splitlines():
  h,n,where=line.split('\t'); assert n not in oldmap
  assert (inner[where.split('!',1)[1]] if '!' in where else H(z.read(where)))==h==H(o.read(n)),n
  oldmap[n]=h
 assert set(oldmap)=={i.filename for i in o.infolist() if not i.is_dir()}
 def nested_tars(r,n):
  with tarfile.open(fileobj=io.BytesIO(r.read(n))) as t:
   return {f.name:H(t.extractfile(f).read()) for f in t if f.isfile()}
 old2='History_Preserved_v2.0.tar.xz'
 hist2=nested_tars(z,old2)
 assert hist2==nested_tars(o,old2)
 def planners(a,n):
  with zipfile.ZipFile(io.BytesIO(a.read(n))) as f:
   assert f.testzip() is None
   return {i.filename:H(f.read(i.filename)) for i in f.infolist() if i.filename.endswith('.build')}
 old_build=planners(o,'Kitava_RF_v2.3_Build_Planner.zip')
 same=planners(z,'Kitava_RF_v2.3_Build_Planner.zip')
 assert old_build==same
 latest='Kitava_RF_v2.4_Build_Planner.zip'
 if latest in names:
  new=planners(z,latest)
  assert all(new[k]==v for k,v in old_build.items()),'historical build modified'
 else: new=old_build
 codes=0
 for n in names:
  if (n.endswith('.pob.txt') or n.endswith('_Import.txt')) and 'v2.4' in n:
   x=n.removesuffix('.pob.txt').removesuffix('_Import.txt')+'.xml'
   if x not in names:continue
   b=z.read(n).strip();assert zlib.decompress(base64.urlsafe_b64decode(b+b'='*(-len(b)%4)))==z.read(x),n;codes+=1
 rec=sum(n.startswith('Campaign-REC-v1.3/') and n.endswith('.xml') for n in oldmap)
 print('outer',len(names),'v2.3_exact',len(oldmap),'v2.0_inside_preserved',len(hist2),'REC',rec,'old_planners',len(old_build),'combined_planners',len(new),'paired_new_pob_codes',codes)
