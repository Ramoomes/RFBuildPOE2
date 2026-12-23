"""Verify saved native logs and independently derive thresholds and link graph sum."""
from pathlib import Path
import csv,json,math,sys
here=Path(sys.argv[1])
series=json.loads((here/'DUAL_ENGINE.json').read_bytes())['results']
for log in ['stable','dev']:
 r={s['id']:s for s in [json.loads(l.removeprefix('SENTRY ')) for l in (here/(log+'.log')).read_text().splitlines() if l.startswith('SENTRY ')]}
 assert r==series
res={}
for stage in ['campaign','lab']:
 for typ in ['engineConditional','externalLightPlusExplicitCount']:
  rows=series[stage+'_sentry']['results']
  reference=series[stage+'_control']['results'][0][typ]['rate']
  b=rows[0][typ]['rate']; slope=next(t[typ]['rate']-b for t in rows if t['N']==1)
  for t in rows: assert math.isclose(t[typ]['rate'],b+slope*t['N'],abs_tol=1e-6)
  count=math.ceil((reference-b)/slope)
  res[stage+'_'+typ]={'crossing_continuous':(reference-b)/slope,'minimum_INTEGER_or_none':count if count<=20 else None,'capped_at':20}
with (here/'links.csv').open() as f:
 rows=list(csv.DictReader(f))
 for r in rows:
  n=int(r['linked_present_N']);m=int(r['directly_taking_chaos_M'])
  # Sum over all directed paths length one, excluding yourself. Minus 10% effect for each linked target, up to 50%.
  k=(1/4)*max(.5,1-n/10)
  extra_to_all=(m*(m-1)+m*(n-m))*k
  assert math.isclose(float(r['layer_aggregate_life_lost_extra']),extra_to_all,abs_tol=1e-8)
res['linked_cases_checked']=len(rows)
print(json.dumps(res,indent=2))
