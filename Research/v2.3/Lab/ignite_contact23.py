#!/usr/bin/env python3
"""Kitava v2.3: deterministic successful refresh and isolated one-pass models.

All rates are conditional calculations, not measured client behaviour. Pinned PoB
finalists supply (active,duration,radius). Pulse period/probability & run speed
are scenario variables, never derived from PoB IgniteChance or Wildfire.
"""
import argparse,csv,math
from pathlib import Path
from collections import defaultdict

def uptime(period,p,horizon):
    """Any success in a finite window with uniformly random pulse phase."""
    if period<=0 or not 0<=p<=1 or horizon<0: raise ValueError()
    q=horizon/period
    # Prevent floating error in integer/one-boundary bins.
    n=math.floor(q)
    return 1-(1-p)**n*(1-p*(q-n))

def max_event_damage(events,limit=math.inf):
    """Integral of the largest still-live Ignite, not sum or latest-only.
    Each event is success_time, active_dps, duration. Times share one clock.
    Do not use when a source actually allows multiple independent Ignites.
    """
    if limit<=0: return 0
    boundaries=defaultdict(list)
    for idx,(t,dps,d) in enumerate(events):
        if d<=0 or dps<=0 or t>=limit: continue
        boundaries[t].append((idx,dps))
        boundaries[min(limit,t+d)].append((idx,None))
    live={};out=0;last=None
    for t,updates in sorted(boundaries.items()):
        if last is not None: out+=(t-last)*max(live.values(),default=0)
        for idx,dps in updates:
            if dps is None: live.pop(idx,None)
            else:live[idx]=dps
        last=t
    return out

def geometry(radius,offset,speed):
    """Stationary point target; perpendicular offset and straight line."""
    if speed<=0: raise ValueError()
    return 2*math.sqrt(max(0,radius*radius-offset*offset))/speed

def pass_tail(probability,active,duration):
    """Expected damage after only one successful application opportunity is credited."""
    return probability*active*duration

def model_rows(rows):
    """Rows accept v2.2 schema or v2.3 native calibrated schema."""
    for r in rows:
        if 'valid' in r and r['valid'].lower() not in ('true','1'): continue
        if (r.get('scenario') or 'pinnacle') not in ('pinnacle','control','neutral'): continue
        try: yield (r.get('candidate') or r['id'],
                    float(r.get('active') or r['calibrated_active']),
                    float(r.get('duration') or r['seconds']),
                    float(r.get('radius') or r['radius_m']))
        except (KeyError,ValueError): continue

def main():
    a=argparse.ArgumentParser();a.add_argument('output',type=Path);a.add_argument('inputs',nargs='+',type=Path)
    s=a.parse_args();s.output.mkdir(parents=True,exist_ok=True)
    unique={}
    for p in s.inputs:
        with p.open(encoding='utf-8-sig',newline='') as f:
            for n,A,D,R in model_rows(csv.DictReader(f)):
                unique[n]=(A,D,R)
    with (s.output/'Success_Interval_Grid.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('candidate','active_assumed','duration_s','radius_m','one_ignite_damage','verified_no_client',
                                  'success_every_s','stationary_dps_if_same_ignite_and_success_is_periodic'))
        for n,(A,D,R) in sorted(unique.items()):
            for T in (.25,.5,1,2,3,4,6,8):
                w.writerow((n,A,D,R,A*D,'model_only',T,A*min(1,D/T)))
    with (s.output/'One_Pass_Sensitivity.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(('candidate','speed_assumed_m_per_s','offset_m','seconds_in_range','opportunity_period_assumed_s',
                                   'chance_assumed_per_opportunity','chance_at_least_one','expected_damage_credit_only_one_full_ignite',
                                   'expected_damage_ignoring_refreshes_and_limiting_tail_to_1s'))
        for n,(A,D,R) in sorted(unique.items()):
            for speed in (4,6,8):
                for b in (0,1.5,2.5,3.5):
                    C=geometry(R,b,speed)
                    for T in (.25,.5,1,2,4):
                        for p in (.25,.5,1):
                            P=uptime(T,p,C)
                            w.writerow((n,speed,b,C,T,p,P,pass_tail(P,A,D),pass_tail(P,A,min(1,D))))
    # Self-test: overlap takes max, weaker reappears only if alive, identical
    # refreshes overlap; no spatial eligibility when outside radius.
    assert max_event_damage([(0,10,3),(1,2,4)]) == 34
    assert max_event_damage([(0,10,3),(1,10,3)]) == 40
    assert max_event_damage([(0,10,3),(1,2,4)],2) == 20
    assert geometry(2,2.5,5) == 0 and uptime(.5,1,.25) == .5
    assert abs(uptime(1,.25,2.5)-.5078125)<1e-14
if __name__=='__main__': main()
