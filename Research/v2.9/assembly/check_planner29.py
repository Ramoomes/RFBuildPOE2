#!/usr/bin/env python3
"""Verify semantic planner outputs on two native trees, not mere parser success."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__)
for name in ('normal','late'):p.add_argument(name,type=Path)
a=p.parse_args()
def read(*logs):
 o={}
 for log in logs:
  for l in log.read_text().splitlines():
   if l.startswith('PLANNER29\t'):
    _,id,n,s,m,x,st=l.split('\t')
    q=json.loads(st);assert q==dict(ascendancy=True,disconnected=0,unknownPassive=[],unknownSkill=[]),(id,q)
    o[id]=(n,s,m,x,q)
 return o
stable=read(a.normal/'stable.log',a.late/'stable.log');dev=read(a.normal/'engine.log',a.late/'engine.log')
assert stable==dev and len(stable)==21,(stable.keys(),dev.keys())
def read_obj(a,b,id):
 for root in (a,b):
  f=root/(id+'.build')
  if f.exists():return json.loads(f.read_bytes())
 raise Exception(id)
def n(v):
 if isinstance(v,dict):return {k:(sorted((n(z) for z in t),key=lambda x:json.dumps(x,sort_keys=True)) if k=='inventory_slots' else n(t)) for k,t in v.items()}
 if isinstance(v,list):return [n(x) for x in v]
 return v
roots=['stable','engine']
for id in stable:
 s,d=[read_obj(a.normal/r,a.late/r,id) for r in roots]
 assert n(s)==n(d),(id,set(s)^set(d),[x for x in set(s)&set(d) if n(s[x])!=n(d[x])])
print(json.dumps({'unique_planner_ids':len(stable),'native_semantic_parity':True,'unknown_or_disconnected':0,
 'inventory_array_order_not_gameplay':True,'game_client_test':False},indent=2))
