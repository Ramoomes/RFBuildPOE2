"""Package and validate exactly one private v3.4 ZIP; does not overwrite anything."""
import argparse,base64,hashlib,io,json,re,zipfile,zlib
from pathlib import Path,PurePosixPath
from xml.etree import ElementTree as ET
from build_human import PIN
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(b):
 with zipfile.ZipFile(io.BytesIO(b)) as z:
  assert not z.testzip(); names=z.namelist()
  assert len(names)==len(set(x.casefold() for x in names))
  for n in names:
   p=PurePosixPath(n)
   assert not p.is_absolute() and str(p)==n and not set(p.parts)&{'..','.'} and not re.search(r'[:*?<>|\\]',n)
  raw=z.read('History/Kitava_RF_v3.3_full.zip');assert sha(raw)==PIN
  manifest={l.split('  ',1)[1]:l.split('  ',1)[0] for l in z.read('MANIFEST_SHA256.txt').decode().splitlines()}
  assert set(manifest)==set(names)-{'MANIFEST_SHA256.txt'}
  for n,h in manifest.items():assert sha(z.read(n))==h,n
  from build_human import decode
  n_install=n_pob=0
  with zipfile.ZipFile(io.BytesIO(raw)) as old:
   for n in names:
    if n.startswith('Planner_Install/') and n.endswith('.build'):
     n_install+=1;assert len(PurePosixPath(n).parts)==2
     x=json.loads(z.read(n));y=json.loads(old.read(n.replace('Kitava-HE2','Kitava-MP1')))
     assert {k:v for k,v in x.items() if k not in ('name','description')}=={k:v for k,v in y.items() if k not in ('name','description')}
    if n.startswith('Adaptive_Progression/') and n.endswith('.xml'):
     n_pob+=1
     raw=z.read(n);orig=old.read(n);stem=n[:-4]
     strip=lambda b:re.sub(rb'<Notes>.*?</Notes>',b'',b,flags=re.S)
     assert strip(raw)==strip(orig)
     assert decode(z.read(stem+'.pob.txt'))==raw
     assert re.sub(r'<rgb\([0-9, ]+\)>\{([^{}]+)\}',r'\1',json.loads(z.read(stem+'.build'))['description'])==ET.fromstring(raw).findtext('Notes')
   assert n_install==n_pob==45
 return dict(archive=sha(b),size=len(b),hashes=len(manifest),profiles=45,v33=PIN)
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('zip',type=Path);p.add_argument('--stage',type=Path);p.add_argument('--prior',type=Path);a=p.parse_args()
 if a.stage:
  prev=a.prior.read_bytes();assert sha(prev)==PIN
  data={f.relative_to(a.stage).as_posix():f.read_bytes() for f in a.stage.rglob('*') if f.is_file() and not f.is_symlink()}
  data['History/Kitava_RF_v3.3_full.zip']=prev
  data['MANIFEST_SHA256.txt']=''.join(f'{sha(data[k])}  {k}\n' for k in sorted(data)).encode()
  with a.zip.open('xb') as f:
   with zipfile.ZipFile(f,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for n,b in sorted(data.items()):z.writestr(n,b,compress_type=zipfile.ZIP_STORED if n.endswith('.zip') else zipfile.ZIP_DEFLATED)
 print(json.dumps(verify(a.zip.read_bytes())))
if __name__=='__main__':main()
