"""Use the previously validated exact contact integral on fresh early mapping builds.
No pulse time or monster health is asserted as observed. Input rows are native test
records; examples are scenario sensitivities only."""
import csv, json, math, sys, importlib.util
from pathlib import Path
p=Path(sys.argv[1]); spec=importlib.util.spec_from_file_location('prior_contact',p); m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.self_test()
results=[]
for file in sys.argv[3:]:
 for line in Path(file).read_text().splitlines():
  if not line.startswith('V41_PRACTICAL\t'):continue
  x=json.loads(line.split('\t',1)[1]);
  if x['level']<45 or x['target']!='None':continue
  for vel in [4,6]:
   for offset in [0,1.2,2.5]:
    for tau in [.5,1]:
     for k in [1,2,3]:
      c=2*math.sqrt(max(0,x['radius']**2-offset**2))/vel
      for h in [1,3,5,10]:
       z=m.measure(x['model'],x['duration'],tau,k,1,c,h)
       results.append(dict(profile=Path(x['file']).stem,level=x['level'],scenario='hypothetical deterministic eligible pulse',v=vel,b=offset,tau=tau,k=k,horizon=h,radius=x['radius'],contact=c,active=x['model'],full=x['one'],**z))
with open(sys.argv[2],'w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=results[0]);w.writeheader();w.writerows(results)
print('scenarios',len(results))
