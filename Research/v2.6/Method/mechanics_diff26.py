#!/usr/bin/env python3
"""Flag additions, removals and changing mechanics across explicit dataset snapshots."""
import csv,hashlib,json,sys
from pathlib import Path
def read(p,keys):
 with p.open(newline='',encoding='utf-8-sig') as f:
  ans={}
  for row in csv.DictReader(f):
   key=tuple(row[k] for k in keys);assert key not in ans,(p,key)
   clean={k:v for k,v in row.items() if k not in ('date','checked_at','source_version','game_patch')}
   ans[key]=hashlib.sha256(json.dumps(clean,sort_keys=True,ensure_ascii=False).encode()).hexdigest()
  return ans
def diff(a,b):
 return dict(added=sorted(set(b)-set(a)),removed=sorted(set(a)-set(b)),changed=sorted(k for k in set(a)&set(b) if a[k]!=b[k]))
if __name__=='__main__':
 if sys.argv[1:]==['--test']:
  assert diff({1:'one',3:'x'},{1:'two',2:'x'})==dict(added=[2],removed=[3],changed=[1]);print('patch diff test PASS')
 else:
  x,y=map(Path,sys.argv[1:3]); k=sys.argv[3:] or ['id']; print(json.dumps(diff(read(x,k),read(y,k)),ensure_ascii=False,indent=2))
