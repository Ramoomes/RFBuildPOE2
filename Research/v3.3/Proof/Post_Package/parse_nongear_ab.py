"""Turn retained pinned-native proof into an absolute/matched single-slot table."""
import argparse,csv,json
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('proof',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
obs={}
for l in a.proof.read_text().splitlines():
 if l.startswith('REOPEN24\t'):
  try:j=json.loads(l.split('\t',1)[1])
  except ValueError:continue
  id=j['id'];assert id not in obs;obs[id]=j
assert 'Control' in obs
b=obs['Control'];assert len(set([b['light'],b['active']]))==2 and abs(b['light']-814859.06502)<1e-7
out=[]
for id,j in sorted(obs.items()):
 pd=j['pools']['drained']['Physical'];caps=j['resists'];s=j['spirit']
 attrs=all(x>=y for x,y in zip(j['attributes'],j['required'])) and s>=0
 gates=pd>=12000 and j['ehp']>=55000 and j['regen']>=300 and j['radius']>=3.7 and all(x>=y for x,y in zip(caps,[90,90,90,75])) and attrs
 out.append(dict(id=id,model_active=j['light'],native_active=j['active'],delta_model_active=j['light']-b['light'],delta_model_pct=(j['light']/b['light']-1)*100,
   duration=j['duration'],one_application=j['light']*j['duration'],radius=j['radius'],ehp=j['ehp'],dry_phys=pd,life=j['life'],regen=j['regen'],res='/'.join(map(str,caps)),
   attr=' / '.join(map(str,j['attributes'])),req=' / '.join(map(str,j['required'])),attr_and_spirit_pass=attrs,spirit=s,defense_gate=gates,protected750_with_unchanged_items=gates and j['light']>=750000,source='Stable; one slot only; all other MP_S_M7 HOLD components untouched; no full-kit or game verification'))
with a.out.open('w',newline='',encoding='utf8') as h:
 w=csv.DictWriter(h,fieldnames=out[0].keys());w.writeheader();w.writerows(out)
print(len(out))
