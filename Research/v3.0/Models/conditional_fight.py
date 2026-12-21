#!/usr/bin/env python3
"""Compare strongest Ignite and independent damage at finite time horizons.

The application schedule and aux coverage are parameters, not empirically fitted.
No standing aura credit outside its window, no overlapping Ignite summation,
and no trigger proc without charge spend.
"""
from dataclasses import dataclass
import csv,itertools,math,argparse
from boss_timing import evaluate, Rotation, impact_events

@dataclass(frozen=True)
class State:
 name:str
 native:float
 dps:float
 duration:float
 reach:float

def windows(t0,period,horizon):
 if period<=0 or t0<0 or horizon<=0:raise ValueError('invalid event schedule')
 t=t0
 while t<horizon:
  yield t;t+=period

def effects(s,starts,horizon,amp=None):
    """If the curse multiplier acts on target mitigation, split effect at its edge.
    A snapshot hypothesis is separate; neither is a new Ignite."""
    mul=[] if amp is None else amp
    out=[]
    for x in starts:
        z=min(horizon,x+s.duration)
        cuts=sorted({x,z,*[k for a,b,_ in mul for k in (a,b) if x<k<z]})
        for a,b in zip(cuts,cuts[1:]):
            m=max([k for l,r,k in mul if l<=a<r],default=1.)
            out.append((a,b-a,s.dps*m))
    return out

def charm_casts(events,energy_need,per_charge=2,energy_multi=1,keep_excess=False):
    if energy_need<=0 or per_charge<=0 or energy_multi<=0:raise ValueError('invalid meta')
    e=0
    for t,c in events:
        if c<0:raise ValueError('negative spent charges')
        if not c:continue
        e+=c*per_charge*energy_multi
        # Max one trigger per event in conservative model. A single event is not assumed to chain.
        if e+1e-10>=energy_need:
            yield t
            e=e-energy_need if keep_excess else 0

def paired(s,horizon,hp,delay,period,typ,coverage,pause=0.):
    starts=list(windows(delay,period,horizon))
    amp=[]; add=[]; all_hits=[]
    if typ=='manual_despair':
        # Hypothesis only, after 0.7s cast + 1.5s activation; downtime between manual casts.
        amp=[(k,k+6.0,1.26) for k in windows(2.2,8.+pause,horizon)]
    if typ=='blasphemy':
        # Hypothesis: periodic presence with 55%/90% contact not assumed permanent.
        amp=[(k,k+period*coverage,1.15) for k in windows(delay,period,horizon)]
    if typ in ('ground_weak','ground_near'):
        # Ground creates competing Ignite; active occupancy and damage unknown, bracket only.
        # The zero trigger case is neutral and not treated as a failed proc.
        if coverage:
            add=[(k,4*coverage,s.dps*(.10 if typ=='ground_weak' else .85)) for k in windows(1.,12.+pause,horizon)]
    if typ=='manual_flame15':
        all_hits=list(impact_events(Rotation(2.683333,2.683333,95.8333,102862.59),horizon,788,57.7,coverage,pause))
    if typ=='bijou_sensitivity':
        uses=[(k,20) for k in windows(1.,6.+pause,horizon)] if coverage else []
        for t in charm_casts(uses,90,per_charge=2,energy_multi=1.,keep_excess=False):
            for k in range(12):
                h=t+.2*(1+k)
                if h<horizon:all_hits.append((h,3883.3831*coverage))
    base=evaluate(hp,horizon,effects(s,starts,horizon),[])
    trial=evaluate(hp,horizon,[*effects(s,starts,horizon,amp),*add],all_hits)
    ttl=lambda x:x if math.isfinite(x) else ''
    return dict(profile=s.name,scenario=typ,H=horizon,target_effective_hp=hp,apply_delay=delay,apply_period=period,
        proposal_coverage=coverage,movement_pause=pause,active_native=s.native,active_light_model=s.dps,
        life_time=s.duration,first_scenario_assumption=delay,base_ttk=ttl(base['ttk_s']),model_ttk=ttl(trial['ttk_s']),
        base_total=base['damage_horizon'],total=trial['damage_horizon'],net=trial['damage_horizon']-base['damage_horizon'],
        direct_independent=trial['direct_damage_horizon'],ground_competes=typ.startswith('ground_'))

def main():
    p=argparse.ArgumentParser();p.add_argument('out');a=p.parse_args()
    ps=[State('Deep618',532465.318359,618758.040303,2.2784810126582,3.7),
        State('DeepEternal',465064.645149,540434.237733,4.7826086956522,3.7)]
    runs=(paired(s,h,hp,d,q,t,c,pause) for s,h,hp,d,q,t,c,pause in itertools.product(
        ps,(10.,25.,60.),(1.6e6,4.5e6,10e6),(.3,1.5,3.),(2.5,5.),
        ('neutral','manual_despair','blasphemy','ground_weak','ground_near','manual_flame15','bijou_sensitivity'),
        (0.,.55,.9),(0.,.8)))
    with open(a.out,'w',newline='') as f:
        row=next(runs);w=csv.DictWriter(f,fieldnames=list(row));w.writeheader();w.writerow(row);w.writerows(runs)
if __name__=='__main__':main()
