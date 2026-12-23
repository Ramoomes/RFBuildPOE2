"""Compare separate engine runs without relying on dictionary member ordering."""
from pathlib import Path
import csv,json,re,sys
d=Path(sys.argv[1])
def rows(p):return [json.loads(l.split('\t',1)[1]) for l in p.read_text().splitlines() if l.startswith('PRESSURE\t')]
all=[]
for df in sorted(d.glob('pressure*_dev.log')):
 sf=df.with_name(df.name.replace('_dev.log','_stable.log'))
 if not sf.exists():continue
 a,b=rows(df),rows(sf)
 assert a and a==b,(df.name,len(a),len(b))
 all.extend(a)
all=[x for x in all if x["build"]!="B082"] # same-family AncientAugment: failed gear diagnostics, not release table
assert len({(d['build'],d['scenario'],d['state']) for d in all})==len(all)
with open(sys.argv[2],'w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['build','scenario','state','interval','crit','overwhelm','survived','native_fractional_damaging_hit_count','stun_threshold','crit_extra_reduction','native_dps_after_defence','regen','net','life_only_seconds'],extrasaction='ignore');w.writeheader();w.writerows(all)
print('matched rows',len(all),'builds',len(set(x['build'] for x in all)))
for n in sorted(set(x['build'] for x in all)):
 a={(x['scenario'],x['state']):x for x in all if x['build']==n}
 print(n,[(s,a[s,'ward0']['survived'],a[s,'all_empty']['survived']) for s in ['phys4k_fast','phys8k_slow','phys4k_crit_pdr20','mixed2k_fire1k_chaos']],a['ground_chaos1k','life_only']['life_only_seconds'])
