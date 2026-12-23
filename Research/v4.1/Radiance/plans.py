import csv,json,itertools
from pathlib import Path
P=Path(__file__).parent
g=[json.loads(l[4:]) for l in (P/'catalog.log').read_text().splitlines() if l.startswith('CAT ')]
D={x['name']:x for x in g if x['types_ok']}
with (P/'Catalog.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=['name','tier','types_ok','family','desc','attr','id']);w.writeheader();w.writerows(sorted(g,key=lambda x:x['name']))
for l in range(45,91,5):
 gate=4 if l<55 else 5
 core=['Searing Flame '+('II' if gate==3 else 'III'),'Ignite '+('II' if gate<5 else 'III'),'Eternal Flame II','Swift Affliction '+('II' if D['Swift Affliction II']['tier']<=gate else 'I'),'Magnified Area II','Fire Attunement','Concentrated Area','Fire Mastery','Wildfire','Fiery Death']
 # engine-compatible but above-tier, conditional, item-specific or duplicate-family outcomes not blindly recommended
 core=[n for n in core if n in D and 0<D[n]['tier']<=gate]
 plan=['BASE','EMPTY']+sorted(D)
 for r in range(2,6):
  for a in itertools.combinations(core,r):
   fam=[v.strip() for n in a for v in D[n]['family'].split(',')]; 
   if len(fam)==len(set(fam)):plan+=['|'.join(a)]
 (P/f'plan{l}.txt').write_text('\n'.join(plan)+'\n')
 print(l,len(plan),core)
