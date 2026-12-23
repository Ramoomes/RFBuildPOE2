#!/usr/bin/env python3
"""Turn separately validated logs into traceable comparisons and parametric sustained envelopes."""
import math,csv,json,sys
from pathlib import Path
root,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
def parse(p,key):
 return [json.loads(l.split('\t',1)[1]) for l in p.read_text().splitlines() if l.startswith(key+'\t')]
def paired(stem,tag):
 s=parse(root/(stem+'_stable.log'),tag);d=parse(root/(stem+'_dev.log'),tag)
 assert s==d and len(s)>0,(stem,len(s),len(d));return s
def write(name,data):
 keys=list(dict.fromkeys(k for x in data for k in x))
 with (out/name).open('w',newline='') as f:
  w=csv.DictWriter(f,keys);w.writeheader()
  for row in data:w.writerow({k:json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(dict,list)) else v for k,v in row.items()})
baseline=paired('baseline','REOPEN24');write('Baseline_Replay.csv',baseline)
axis=paired('axes','AXIS26')
for b in {x['blackflame'] for x in axis}:
 t=next(x['native_active'] for x in axis if x['blackflame']==b and x['id']=='baseline')
 for x in axis:
  if x['blackflame']==b:x['delta_native_absolute']=x['native_active']-t;x['delta_native_percent']=100*(x['native_active']/t-1)
write('Scaling_Axes.csv',axis)
write('Catalyst_Controls.csv',paired('catalyst','RING26'))
a=paired('equipment','EQUIP26')+paired('recap','EQUIP26')
orig={v['id']:v for v in baseline}; reduce=[]
for x in a:
 r={k:v for k,v in x.items() if k not in {'gear','skills'}}
 parent=next((p for p in ('K115','M004') if p in x['id']),'M000')
 o=orig[parent]
 r.update(comparison_parent=parent,cap_pass=x['res']==[90,90,90,75],attr_pass=all(n>=k for n,k in zip(x['att'],x['required'])),
          active_delta=x['external_light']-o['light'],active_delta_pct=100*(x['external_light']/o['light']-1),
          ehp_delta=(x.get('ehp',0) or 0)-o['ehp'],drained_delta=x['drained']-o['pools']['drained']['Physical'],
          single_ignite=x['external_light']*x['native_duration'])
 for t in (1,2,3,4,5,6,8):r[f'guaranteed_equal_reapply_{t}s']=x['external_light']*min(1,x['native_duration']/t)
 reduce.append(r)
write('Equipment_Cases.csv',reduce)
keys=('external_light','external_radius','single_ignite','ehp','drained','regen','move')
p=[t for t in reduce if t['scenario']=='neutral' and t['cap_pass'] and t['attr_pass'] and t['spirit']>=0
   and 'GLOOM' not in t['id'] and not t['id'].startswith('BLUE')]
res=[t for t in p if not any(all(u[k]>=t[k] for k in keys) and any(u[k]>t[k] for k in keys) for u in p)]
write('Equipment_Pareto.csv',res)
print(f'{len(baseline)} baseline, {len(axis)} paired axes, {len(a)} paired equipment rows, {len(p)} numerically capped/attribute/Spirit, {len(res)} numeric Pareto (not market gates)')
