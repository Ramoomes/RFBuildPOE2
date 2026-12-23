"""Aggregate actually completed native outputs; never promote absent Dev evidence."""
import sys,json,csv,math
from pathlib import Path
p=Path(sys.argv[1]);out=Path(sys.argv[2]);manifest=json.loads((p/'WitnessManifest.json').read_text())
def read(files):
 rr={}
 for f in files:
  if not f.is_file():continue
  for l in f.read_text().splitlines():
   if l.startswith('REOPEN24\t'):
    r=json.loads(l.split('\t',1)[1]);tag=r['id'].removeprefix('JW33_')
    assert tag in manifest
    if tag in rr:assert r==rr[tag]
    rr[tag]=r
 return rr
s=read([p/'Stable.log',p/'Ruby_stable.log',p/'Lexd_stable.log',p/'Luminous_stable.log',p/'Natural_stable.log'])
d=read([p/'Dev.log',p/'Ruby_dev.log',p/'Lexd_dev.log',p/'Luminous_dev.log',p/'Natural_dev.log'])
assert 'Base' in s
b=s['Base'];rows=[]
for tag,src in sorted(manifest.items()):
 if tag not in s:continue
 r=s[tag];v=d.get(tag)
 if v is not None:assert r==v,(tag,r,v)
 passes=(r['pools']['drained']['Physical']>=12000 and r['ehp']>=55000 and r['regen']>=300 and r['radius']>=3.7 and r['resists']==[90,90,90,75] and r['spirit']>=0 and all(a>=q for a,q in zip(r['attributes'],r['required'])))
 rows.append(dict(case=tag,match='STABLE_AND_DEV' if v is not None else 'STABLE_ONLY_DEV_PENDING',source='; '.join(sorted({o['witness_url'] for o in src['swaps']})),model=r['light'],native=r['active'],active_delta_percent=100*(r['light']/b['light']-1),duration=r['duration'],one_application=r['light']*r['duration'],dry_phys=r['pools']['drained']['Physical'],ehp=r['ehp'],regen=r['regen'],radius=r['radius'],res='/'.join(map(str,r['resists'])),spirit=r['spirit'],attr='/'.join(map(str,r['attributes'])),protection_gate=passes,market='UNKNOWN',complete_basket='NO; all other M7 slots unchanged',sha=src['fixtureSHA']))
if 'A_Lexd_Exact' in s:
 a=s['A_Lexd_Exact']; assert all(a[k]==b[k] for k in ('light','active','pools','ehp','regen','resists','radius'))
out.mkdir(parents=True,exist_ok=True)
with (out/'Witness_Native_AB.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,list(rows[0]));w.writeheader();w.writerows(rows)
print('native Stable',len(s),'Dev',len(d),'expected',len(manifest))
