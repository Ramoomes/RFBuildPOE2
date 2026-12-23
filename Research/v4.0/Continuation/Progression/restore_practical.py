"""Restore the existing owner-only HE3 Planner and canonical adaptive XML/code pairs without exposing or changing them. Python 3, offline.
Usage: python restore_practical.py HE3.zip V34.zip DEST (empty or matching files only).
"""
import base64, zlib, hashlib, csv, io, json, zipfile, sys
from pathlib import Path,PurePosixPath
from collections import Counter
def sha(s): return hashlib.sha256(s).hexdigest()
def build(h,v,dest):
 dest=Path(dest)
 def put(name,raw):
  n=PurePosixPath(name);assert not n.is_absolute() and '..' not in n.parts
  p=dest.joinpath(*n.parts);p.parent.mkdir(parents=True,exist_ok=True)
  if p.exists(): assert p.read_bytes()==raw,name
  else: p.write_bytes(raw)
 with zipfile.ZipFile(h) as he,zipfile.ZipFile(v) as ad:
  m={r['file']:r['sha256'] for r in csv.DictReader(io.StringIO(he.read('SHA256SUMS.csv').decode('utf-8-sig')))}
  a={r.partition('  ')[2]:r.partition('  ')[0] for r in ad.read('MANIFEST_SHA256.txt').decode('utf8').splitlines() if '  ' in r}
  def exact(z,name,manifest):
   b=z.read(name);assert sha(b)==manifest[name],name;return b
  planner={r['filename']:r for r in csv.DictReader(io.StringIO(exact(he,'Planner_Install/MANIFEST.csv',m).decode('utf-8-sig')))}
  xmls={PurePosixPath(n).name.removesuffix('.xml').replace('Kitava-Adaptive-','Kitava-HE3-')+'.build':n for n in ad.namelist() if n.startswith('Adaptive_Progression/') and n.endswith('.xml')}
  assert len(planner)==45 and xmls.keys()==planner.keys()
  levels=Counter()
  rows=[]
  for fn,rec in sorted(planner.items()):
   n='Planner_Install/'+fn;card=exact(he,n,m);assert sha(card)==rec['sha256'];put(n,card)
   name=json.loads(card)['name'];lvl=int(rec['level'])
   if 'Основной' in name: levels[lvl]+=1
   x=xmls[fn];s=x[:-4]+'.pob.txt';raw=exact(ad,x,a);txt=exact(ad,s,a);c=txt.strip();assert zlib.decompress(base64.urlsafe_b64decode(c+b'='*(-len(c)%4)))==raw
   xml='PoB_Practical/'+x.removeprefix('Adaptive_Progression/');code=xml[:-4]+'.pob.txt';put(xml,raw);put(code,txt)
   rows.append([lvl,'Основной' if 'Основной' in name else 'Альтернатива',n,xml,code,sha(card),sha(raw),sha(txt)])
  assert len(levels)==22 and max(levels.values())==min(levels.values())==1
  for n in ['Planner_Install/MANIFEST.csv','Planner_Install/INSTALL_RU.md','Install-Planner.ps1','install_planner.py']: put(n,exact(he,n,m))
  for n in ['Tables/CARD_LAYOUT.csv','Tables/FULL_LINKS.csv','QA/REPORT_RU.md']:
   put('Human_Edition/'+n,exact(he,n,m))
  s=io.StringIO();w=csv.writer(s);w.writerow(['level','type','planner','xml','code','planner_sha256','xml_sha256','code_sha256']);w.writerows(rows);put('Human_Edition/INDEX.csv',s.getvalue().encode('utf-8-sig'))
  out=dict(source_HE3=sha(Path(h).read_bytes()),source_adaptive_3_4=sha(Path(v).read_bytes()),unchanged_planner=45,unchanged_xml=45,exact_code_roundtrips=45,levels=sorted(levels),main=22,alternatives=23,new_game_client_test=False)
  put('Human_Edition/COPY_VERIFICATION.json',(json.dumps(out,indent=2)+'\n').encode());print(out)
if __name__=='__main__':build(*sys.argv[1:])
