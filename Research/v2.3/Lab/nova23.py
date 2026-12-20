#!/usr/bin/env python3
"""Single observed-ignite Frostflame Nova scenario, no use of game telemetry."""
import csv,sys
from pathlib import Path

def repeating(period,duration,click_delay=None,T=16):
    """At t=0 an assumed success. Identical later successes every period.
    If clicked while first Ignite is present at click_delay, refresh it once
    and lock new applications until the refreshed Ignite ends.
    Native notice does not establish repeatable self-extension.
    """
    if not 0<period or not 0<duration:raise ValueError()
    intervals=[(0,duration)]
    t=period
    while t<T:
        intervals.append((t,t+duration))
        t+=period
    if click_delay is not None and 0 <= click_delay < duration:
        # Before click later identical successes remain retained, not added.
        lock_to=click_delay+duration
        intervals=[v for v in intervals if v[0]<=click_delay or v[0]>=lock_to]
        intervals.append((click_delay,lock_to))
        intervals.sort()
    e=0;length=0
    for a,b in intervals:
        length+=max(0,min(T,b)-max(e,a))
        e=max(e,b)
    return length

def single(duration,a,lag,cap=8.0):
    if not 0 <= lag < duration:return a*min(duration,cap)
    return a*min(duration+lag,cap)

if __name__=='__main__':
 p=Path(sys.argv[1])
 with (p/'Normal_Native_and_Model.csv').open() as f:
  rows={x['id']:x for x in csv.DictReader(f) if x['scenario']=='pinnacle' and x['valid']=='True'}
 names=list(n for n in rows if any(n.startswith(k) for k in ('T000','T001','T016','T017','T042','M009','M014','M021','M023')))
 with (p/'Frostflame_Nova_Refresh_Lock_Model.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(('id','active_model','duration_s','nova_cast_after_first_ignite_s','total_window_s','periodic_native_ignite_success_interval_s_assumed','raw_no_click_dps','raw_single_click_dps','one_application_capped_no_click_damage','one_application_capped_one_cast_damage'))
  for key in names:
   z=rows[key];D=float(z['seconds']);A=float(z['calibrated_active'])
   for period in (.25,.5,1,2,3,4,6,8):
    for lag in (.75,1.5,2.25,3,4.5):
     w.writerow((key,A,D,lag,8,period,A*repeating(period,D,None,8)/8,A*repeating(period,D,lag,8)/8,A*min(D,8),single(D,A,lag)))
 assert repeating(4,2.67,2.33,8)<repeating(4,2.67,None,8)
 assert repeating(4,2.67,1.0,8)>repeating(4,2.67,None,8)
