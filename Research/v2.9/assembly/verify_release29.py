#!/usr/bin/env python3
"""Check root delivery: preservation, exact codes, active sets, semantic Planner parity."""
import argparse,base64,csv,json,hashlib,zlib,zipfile
from pathlib import Path
from xml.etree import ElementTree as E
from pack29 import verify
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('archive',type=Path);p.add_argument('parent_sha')
a=p.parse_args()
out={}
with zipfile.ZipFile(a.archive) as z:
 out.update(verify(z,a.parent_sha))
 name='Kitava_RF_v2.9.xml'
 b=z.read(name);sha=lambda s:hashlib.sha256(s).hexdigest()
 q=E.fromstring(b)
 assert len(q.findall('Tree/Spec'))==265
 out['master_sha256']=sha(b)
 out['loadouts']=len(q.findall('Tree/Spec'))
 def decode(s):
  x=s.strip();return zlib.decompress(base64.urlsafe_b64decode(x+b'='*(-len(x)%4)))
 assert decode(z.read('Kitava_RF_v2.9_Import.txt'))==b
 n=[k for k in z.namelist() if k.endswith('.pob.txt') and k[:-8]+'.xml' in z.namelist()]
 new=[k for k in n if 'v2.9/' in k or 'v2.9_Standalone/' in k]
 for k in new:assert decode(z.read(k))==z.read(k[:-8]+'.xml'),k
 for k in [k for k in z.namelist() if k.startswith('Public/v2.9/Planner/') and k.endswith('.build')]:
  assert len(json.loads(z.read(k))['passives'])>0,k
 out['exact_new_code_pairs']=len(new)
 out['direct_new_planner_files']=sum(1 for n in z.namelist() if n.endswith('.build') and ('v2.9/' in n or 'v2.9_Standalone/' in n))
 out['sha256']=sha(a.archive.read_bytes())
 out['size_bytes']=a.archive.stat().st_size
 print(json.dumps(out,indent=2))
