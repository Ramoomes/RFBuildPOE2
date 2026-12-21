"""Independent v3.3 ZIP readback, no network, no files touched, no client."""
import argparse,base64,collections,hashlib,io,json,re,unicodedata,zipfile,zlib
from pathlib import Path,PurePosixPath
from xml.etree import ElementTree as ET
ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('final',type=Path);ap.add_argument('v32',type=Path);a=ap.parse_args()
h=lambda b:hashlib.sha256(b).hexdigest()
f=zipfile.ZipFile(a.final);old=zipfile.ZipFile(a.v32)
for z in (f,old):
 assert z.testzip() is None
 seen=set()
 for x in z.namelist():
  d=PurePosixPath(x);cx=unicodedata.normalize('NFC',x).casefold()
  assert d.is_absolute()==False and not ({'.','..'}&set(d.parts)) and cx not in seen and '\\' not in x
  seen.add(cx)
mn=next(n for n in f.namelist() if n in {'MANIFEST_SHA256.txt','SHA256SUMS.txt'})
m={n:hsh for hsh,n in [s.split('  ',1) for s in f.read(mn).decode().splitlines() if s]}
assert set(m)==set(f.namelist())-{mn}
for n,sh in m.items():assert h(f.read(n))==sh,n
stable_names=[n for n in old.namelist() if n.startswith(('Adaptive_Progression/','Planner_Install/')) or n in ('Install-Planner.ps1','install_planner.py')]
for n in stable_names:assert f.read(n)==old.read(n),n
assert len([n for n in stable_names if n.startswith('Planner_Install/') and n.endswith('.build')])==45
n='History/Kitava_RF_v3.2_MasterPlan_checkpoint.zip'; historical=f.read(n);assert historical==a.v32.read_bytes()
chain={'3.2':h(historical)};z=zipfile.ZipFile(io.BytesIO(historical))
for ver in ('3.1','3.0','2.9','2.8'):
 p=[n for n in z.namelist() if n.endswith(f'Kitava_RF_v{ver}_full.zip')];assert len(p)==1,p
 oldraw=z.read(p[0]);chain[ver]=h(oldraw);z=zipfile.ZipFile(io.BytesIO(oldraw));assert z.testzip() is None
rec=[n for n in z.namelist() if n.endswith('.xml') and ('REC v1.3' in n or '/REC/' in n or 'v1.3' in n and 'REC' in n)]
assert len(rec)==16,rec
ids=collections.defaultdict(dict)
for n in f.namelist():
 if n in stable_names:continue
 leaf=n.rsplit('/',1)[-1];k=next((s for s in ('.xml','.pob.txt','.build') if leaf.endswith(s)),None)
 if k:
  assert k not in ids[leaf[:-len(k)]],n
  ids[leaf[:-len(k)]][k]=n
triples=pairs=0
for id,mi in ids.items():
 assert '.xml' in mi and '.pob.txt' in mi, (id,mi)
 raw=f.read(mi['.xml']);code=f.read(mi['.pob.txt']).strip();assert zlib.decompress(base64.urlsafe_b64decode(code+b'='*(-len(code)%4)))==raw,id
 x=ET.fromstring(raw)
 if '.build' in mi:
  assert mi['.xml'].startswith(('Research/v3.3/Builds/','Research/v3.3/Finalists/')),mi
  plan=json.loads(f.read(mi['.build']));assert x.findtext('Notes')==plan['description'] and plan['passives'] and plan['skills'],id
  triples+=1
 else:
  assert mi['.xml'].startswith('Research/v3.3/Economy/Selected_MidPoB/'),mi
  pairs+=1
 for n in mi.values():
  if n.endswith('.pob.txt'):continue
  b=f.read(n).decode('utf-8-sig')
  assert not re.search(r'(?i)bearer [A-Za-z0-9_-]{20,}|-----BEGIN .*?PRIVATE KEY-----|gh[pousr]_[A-Za-z0-9]{20,}|/home/agent/|/workspace/scratch/',b),n
print(json.dumps({'archive':a.final.name,'sha':h(a.final.read_bytes()),'bytes':a.final.stat().st_size,'entries':len(m),'preserved_practical_entries':len(stable_names),'exact_new_triplets':triples,'economy_research_pairs':pairs,'history_chain':chain,'rec_through_v28':len(rec),'testzip':'PASS','live':False},indent=2))
