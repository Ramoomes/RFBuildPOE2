"""Independent pairwise Decimal decision in separated cohorts. No game nor price data."""
import csv,json,sys
from decimal import Decimal as D
from pathlib import Path
from collections import Counter
def run(p):
 rows=list(csv.DictReader(p.open())); out={}; eps=D('1e-6');base=['model','full_ignite','radius','movement','dry_physical','dry_fire','dry_cold','dry_lightning','dry_chaos','ehp','regen','life','postmitigation_loss_180s','freeze_immune','chill_immune','free_spirit']
 for cohort,n in Counter(r['cohort'] for r in rows).items():
  s=[r for r in rows if r['cohort']==cohort]; extra=[] if cohort.startswith('neutral') else ['time_of_need','withering','generic_life_recoup_pct','-expedition_boons_required','-requires_dialla','-blasphemy_link_slots']
  def vec(r):return [D(r[k[1:]])*-1 if k.startswith('-') else D(r[k]) for k in base+extra]
  vs={r['id']:vec(r) for r in s};counts=0
  for r in s:
   src=vs[r['id']]
   better_keys={x for x,v in vs.items() if not any(ii<jj-eps for ii,jj in zip(v,src)) and any(ii>jj+eps for ii,jj in zip(v,src))}
   assert better_keys==set(filter(None,r['dominators_in_cohort'].split(';')))
   assert (not better_keys)==(r['nondominated_observed_projection']=='True')
   assert r['whole_kit_div']=='UNKNOWN' and r['client_sustained_dps']=='UNMEASURED'
   counts+=not bool(better_keys)
  out[cohort]={'eligible':len(s),'nondominated_measured_projection':counts}
 return {'independent_verified':out,'global_optimum':False,'items_and_price_not_ranked':True}
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1])),indent=2))
