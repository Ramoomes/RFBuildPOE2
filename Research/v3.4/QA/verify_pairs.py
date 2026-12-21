"""Verify every installed Build Planner, source PoB, import code and stage manifest exactly."""
import argparse, base64, csv, hashlib, io, json, re, unicodedata, zipfile, zlib
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as E
from audit_cards import visible, keyname
p=argparse.ArgumentParser();p.add_argument('before',type=Path);p.add_argument('after',type=Path);a=p.parse_args()
def view(x):
 if x.is_file():
  z=zipfile.ZipFile(x)
  assert z.testzip() is None
  keys=z.namelist();assert len(keys)==len(set(keys))
  return set(keys),z.read
 return {y.relative_to(x).as_posix() for y in x.rglob('*') if y.is_file()},lambda n:(x/n).read_bytes()
old,prev=view(a.before);new,read=view(a.after)
def code(b):b=b.strip();return zlib.decompress(base64.urlsafe_b64decode(b+b'='*(-len(b)%4)))
notes=re.compile(rb'<Notes>.*?</Notes>',re.S)
proof=[]; role=Counter()
for n in sorted(old):
 if not n.startswith('Adaptive_Progression/') or not n.endswith('.xml'):continue
 oldx=prev(n); newx=read(n); assert notes.sub(b'',oldx)==notes.sub(b'',newx),n
 assert code(read(n[:-4]+'.pob.txt'))==newx,n
 txt=E.fromstring(newx).findtext('Notes')
 orig=n.rsplit('/',1)[-1]
 id=orig.replace('Kitava-Adaptive','').removesuffix('.xml')
 pth='Planner_Install/Kitava-HE2'+id+'.build'
 def compare(src,dst):
  oldj=json.loads(prev(src));newj=json.loads(read(dst))
  assert {k:v for k,v in oldj.items() if k not in ('name','description')}=={k:v for k,v in newj.items() if k not in ('name','description')},(src,dst)
  assert visible(newj['description'])[0]==unicodedata.normalize('NFC',txt),dst
  return newj
 install=compare('Planner_Install/Kitava-MP1'+id+'.build',pth)
 compare(n[:-4]+'.build',n[:-4]+'.build')
 l=int(E.fromstring(newx).find('Build').get('level')); label=install['description']
 if re.search(r'\bОсновной\b',txt.splitlines()[0],re.I):role[l]+=1
 proof.append((pth,l,len(txt)))
assert len(proof)==45
assert {n for n in new if n.startswith('Planner_Install/') and n.endswith('.build')}=={q[0] for q in proof}
assert role==Counter({l:1 for _,l,_ in proof}),role
lst={r['filename']:r for r in csv.DictReader(io.StringIO(read('Planner_Install/MANIFEST.csv').decode('utf-8-sig')))}
for n,_,_ in proof:assert hashlib.sha256(read(n)).hexdigest()==lst[n.rsplit('/',1)[-1]]['sha256']
print(json.dumps(dict(profiles=45,levels=len(role),max_visible=max(x[2] for x in proof),min_visible=min(x[2] for x in proof),same_pob_except_notes=True,exact_code=True,exact_planner_payload_except_title_description=True,exact_flat_install_sha=True),ensure_ascii=False))
