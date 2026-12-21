"""Conservative offline preflight. Reads files only. Does not buy, fetch or verify a listing."""
import csv,sys
from datetime import datetime,timedelta,timezone
from decimal import Decimal as D,InvalidOperation
REQUIRED_EXTRAS=('gems_supports_sockets','instills_quality_crafts','other_required_components')
def calc(reference,quote,profile,now,cap=None,spent=None,max_age_hours=1):
 ref={(r['slot'],r['required_signature']) for r in reference if r['profile']==profile};pending=set(ref);quotes=[r for r in quote if r['profile']==profile];seen=set();used=set();total=D(0);gold=0;bad=[]
 if not ref:raise ValueError('unknown baseline')
 if cap is not None and (not cap.is_finite() or cap<0):raise ValueError('invalid cap')
 if spent is not None and (not spent.is_finite() or spent<0):raise ValueError('invalid spent')
 for row in quotes:
  slot,sig=row['slot'],row['required_signature'];key=(slot,sig)
  if key not in ref or key in seen:bad.append('unexpected_or_duplicate:'+slot);continue
  seen.add(key)
  if row['disposition']=='unquoted': continue
  if row['disposition']=='owned':
   if row.get('verified_owned_or_self_found')=='yes' and row.get('candidate_signature')==sig:pending.discard(key)
   else:bad.append('unverified_owned:'+slot)
   continue
  try:
   stamp=datetime.fromisoformat(row['observed_utc'].replace('Z','+00:00'));q=D(row['total_amount']);g=int(row['instant_buyout_gold']);lot=row['quote_ref']
   ok=(row['disposition']=='offer' and row['league']=='Conquerors of Wraeclast' and row['unit_currency']=='Divine' and row['candidate_signature']==sig and q.is_finite() and q>0 and g>=0 and stamp.tzinfo and timedelta(0)<=now-stamp<=timedelta(hours=max_age_hours) and lot and lot not in used)
  except (ValueError,TypeError,KeyError,InvalidOperation):ok=False
  if not ok:bad.append('invalid_or_stale:'+slot);continue
  used.add(lot);pending.discard(key);total+=q;gold+=g
 state='OVER_MINIMUM' if cap is not None and total+(spent if spent is not None else D(0))>cap else ('HOLD_DATA' if pending or bad or spent is None or cap is None else 'EQUIPMENT_INPUTS_ONLY')
 return dict(status=state,priced_gear_divine=str(total),buyout_gold=gold,missing_slots=sorted(k[0] for k in pending),invalid=bad,auxiliary_gates_not_priced=REQUIRED_EXTRAS,whole_plan_affordability='NOT_CERTIFIED',note='Not a reservation. Divine asks only; spending and Gold accounts remain separate. Exact signature preflight is conservative, rerun PoB for viable substitutes.')
if __name__=='__main__':
 import argparse,json
 p=argparse.ArgumentParser();p.add_argument('reference');p.add_argument('quote');p.add_argument('profile');p.add_argument('--cap',type=D);p.add_argument('--spent',type=D);a=p.parse_args()
 def read(f):
  with open(f,encoding='utf8',newline='') as h:return list(csv.DictReader(h))
 print(json.dumps(calc(read(a.reference),read(a.quote),a.profile,datetime.now(timezone.utc),a.cap,a.spent),ensure_ascii=False,indent=2))

