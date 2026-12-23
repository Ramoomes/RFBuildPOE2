from pathlib import Path
import csv,json
P=Path(__file__).parent
D={r['name']:r for r in csv.DictReader((P/'Catalog.csv').open())}
def tab(f):return list(csv.DictReader(f.open(),delimiter='\t'))
R={r['links']:float(r['active']) for r in tab(P/'l65.tsv')}; base=R['EMPTY']
rows=[]; counted=set(); nreg=0; hidden=[]; paid=[]; regMax=(0,''); minDelta=0; nonzero=0
for i in range(4):
 q=tab(P/f'pairs{i}.tsv');e=set((P/f'pairs{i}.txt').read_text().splitlines());assert len(q)==len(e)==3248
 assert e=={r['links'] for r in q} and e.isdisjoint(counted);counted.update(e)
 for r in q:
  a,b=r['links'].split('|');x=float(r['active']);va,vb=R[a],R[b]; expected=va*vb/base; regular=all(int(D[n]['tier'])>0 for n in (a,b));nreg+=regular
  if regular:regMax=max(regMax,(x,r['links']))
  if min(va,vb)>0 and x>max(va,vb)*1.01 and x>expected*1.01:
   o={'links':r['links'],'each':[va,vb],'pair':x,'product_reference':expected,'uplift_above_prod_pct':round(100*(x/expected-1),3)}
   if regular:hidden.append(o)
   else:paid.append(o)
  nonzero+=(x>0)
p={'pairs_distinct':len(counted),'both_regular':nreg,'at_least_one_special_or_noncut':len(counted)-nreg,'positive_active':nonzero,'max_regular':[round(regMax[0],3),regMax[1]],'positive_synergy_definition':'paired modeled active > each singleton by >1% AND > multiplicative reference by >1%; fixed no conditional buffs; not a measure of utility or actual sustain','positive_regular':sorted(hidden,key=lambda o:-o['uplift_above_prod_pct']),'positive_special_cases':sorted(paid,key=lambda o:-o['uplift_above_prod_pct']),'missing':'Two Tier=0 together excluded by research scope, not all illegal. Hit/crit/kill/event conditional value not assumed.'}
(P/'Pair_Audit.json').write_text(json.dumps(p,ensure_ascii=False,indent=2)+'\n');print({k:v for k,v in p.items() if k not in ('positive_special_cases','missing','positive_synergy_definition')});print('positive special cases',len(paid))
