#!/usr/bin/env python3
"""Radiance sensitivity model, not a calibrated PoE simulator. Python stdlib only."""
from __future__ import annotations
from dataclasses import dataclass, replace
from collections import defaultdict
from typing import Iterable
import argparse, csv, math, random, statistics

@dataclass(frozen=True)
class Build:
    name: str
    rate: float
    duration: float
    radius: float
    move_mult: float = 1.
    chance_mult: float = 1.
    native_p: float | None = None
    blind_rate: float | None = None
    blind_duration: float | None = None
    spread_radius: float = 0.
    spread_period: float = .5
    dmg_type: str = 'chaos'
    reference_res: float = 0.
    # Applied only if explicitly enabled in the scenario, separate from snapshot rate.
    despair: float = 0.
    wither_per_stack: float = 0.

@dataclass(frozen=True)
class Scenario:
    name: str
    hp: float
    count: int
    longitudinal: float
    lateral: float
    velocity: float
    period: float
    p0: float
    horizon: float
    p_model: str = 'effective' # effective, threshold-linear, guaranteed
    fire_roll: float = 0.
    ailment_threshold: float = 1.
    chance_roll_ratio: float = 1.
    fire_res: float = 0.
    chaos_res: float = 0.
    blind_on: float = math.inf
    blind_for: float = 0.
    despair_on: bool = False
    wither_interval: float = math.inf
    wither_cap: int = 0
    rule: str = 'strongest' # strongest or expiry
    spread_duration: str = 'remaining'
    detour_seconds: float = 1.
    fixed_phase: float | None = None
    route_margin: float = 5.5
    external_fire_hit_period: float = math.inf
    external_fire_p_add: float = 0.
    flammability_window: float = 8.
    assume_pulse_stacks: bool = False
    pulse_flammability: float = .2
    flammability_gate: float = .5
    reset_flammability_on_success: bool = False

def single_windows(rate, duration, hp, first=0., windows=(1.,2.,3.,5.)):
    return (rate*duration, *(rate*min(duration,max(0.,t-first)) for t in windows),
            first+hp/rate if rate>0 and hp<=rate*duration else math.inf)

def k_chance(b: Build,s: Scenario):
    if s.p_model=='guaranteed': return 1.
    if s.p_model=='nonhit-threshold': return 1.  # not a chance; the separate magnitude state gates it
    # Base tooltip for Fire hits only: 1% for each 5% Threshold. Using a faux roll
    # here is a sensitivity hypothesis, not a verified Radiance implementation.
    if s.p_model=='threshold-linear':
        return min(1.,max(0.,.2*s.fire_roll*s.chance_roll_ratio/s.ailment_threshold*b.chance_mult))
    if s.p_model=='native-proxy':
        if b.native_p is None: raise ValueError('native probability not supplied')
        return min(1.,max(0.,b.native_p*b.chance_mult))
    if s.p_model=='effective': return min(1.,max(0.,s.p0*b.chance_mult))
    raise ValueError(s.p_model)

def simulate(b: Build,s: Scenario,seed:int):
    if s.period<=0 or s.horizon<=0 or s.count<1 or s.hp<=0 or b.duration<=0 or b.radius<0 or (b.spread_radius>0 and b.spread_period<=0) or s.ailment_threshold<=0 or s.velocity<0 or b.move_mult<=0 or not (0<=b.reference_res<1):
        raise ValueError('invalid input')
    if s.wither_cap and s.wither_interval<=0: raise ValueError('nonpositive Wither cadence')
    if s.rule not in ('strongest','expiry') or s.spread_duration not in ('remaining','refresh'): raise ValueError('unknown apply/spread rule')
    if (b.blind_rate is None)!=(b.blind_duration is None): raise ValueError('incomplete Blind snapshot')
    rng=random.Random(seed)
    geom=[(0.,0.)]+[(rng.uniform(-s.longitudinal,s.longitudinal),rng.uniform(-s.lateral,s.lateral)) for _ in range(s.count-1)]
    v=s.velocity*b.move_mult
    if v:
        x0=-s.route_margin-s.longitudinal
        passed=[((x-x0-math.sqrt(max(0.,b.radius*b.radius-y*y)))/v,(x-x0+math.sqrt(max(0.,b.radius*b.radius-y*y)))/v) if abs(y)<b.radius else (math.inf,-math.inf) for x,y in geom]
    else:
        passed=[(0.,s.horizon) if math.hypot(x,y)<b.radius else (math.inf,-math.inf) for x,y in geom]
    travel_seconds=2*(s.route_margin+s.longitudinal)/v if v else s.horizon
    near=[[j for j,(u,w) in enumerate(geom) if j!=i and math.hypot(x-u,y-w)<=b.spread_radius] for i,(x,y) in enumerate(geom)]
    p=k_chance(b,s)
    added_by_pulses=[[] for _ in geom]
    if s.external_fire_hit_period<=0 or s.flammability_window<=0 or s.external_fire_p_add<0 or s.pulse_flammability<0 or s.flammability_gate<=0: raise ValueError('invalid Flammability stack scenario')
    events=defaultdict(set)
    phase=rng.uniform(0,s.period) if s.fixed_phase is None else s.fixed_phase
    for i in range(max(0,math.ceil((s.horizon-phase)/s.period))):
        events[phase+i*s.period].add('pulse')
    if b.spread_radius>0:
        for i in range(1,math.ceil(s.horizon/b.spread_period)):
            events[i*b.spread_period].add('spread')
    if s.despair_on:
        for a,z in passed:
            for edge in (a,z):
                if 0<edge<s.horizon: events[edge].add('aura_edge')
    if s.wither_cap:
        for i in range(1,math.ceil(s.horizon/s.wither_interval)):
            events[i*s.wither_interval].add('wither')
    events[s.horizon].add('end')
    hp=[s.hp]*s.count; active=[[] for _ in hp]
    first=[math.inf]*s.count; killed=[math.inf]*s.count
    damage=0.; states=sorted(events); t0=0.; wither=[0]*s.count; blinded_apps=0; direct_apps=0; spreads=0
    chosen_res=s.chaos_res if b.dmg_type=='chaos' else s.fire_res
    def resistance(j,t):
        # Uses Radiance radius as a sensitivity placeholder for the curse reach.
        curse=s.despair_on and b.dmg_type=='chaos' and passed[j][0]<=t<passed[j][1]
        return max(0.,1-chosen_res+(b.despair if curse else 0.))/(1-b.reference_res)
    def add(j,t,dps,dur,kind):
        nonlocal blinded_apps,direct_apps,spreads
        if hp[j]<=0 or dur<=0 or (s.rule=='expiry' and active[j]): return
        old=active[j]
        if any(r>=dps and e>=t+dur for r,e,_ in old): return
        # Dominated ignites can never become strongest prior to their expiry.
        active[j]=[(r,e,d) for r,e,d in old if not (r<=dps and e<=t+dur)]+[(dps,t+dur,dur)]
        first[j]=min(first[j],t)
        if kind=='direct': direct_apps+=1
        if kind=='blind': direct_apps+=1; blinded_apps+=1
        if kind=='spread': spreads+=1
    for t in states:
        for j, stack in enumerate(active):
            if hp[j]<=0 or not stack: continue
            rate_multiplier=resistance(j,t0)*(1+wither[j]*b.wither_per_stack)
            lo=t0
            for hi in sorted({t}|{e for _,e,_ in stack if t0<e<t}):
                dps=max((r for r,e,_ in stack if e>lo),default=0.)*rate_multiplier
                hit=min(hp[j],dps*(hi-lo))
                hp[j]-=hit
                damage+=hit
                if hp[j]<=0:
                    killed[j]=lo+hit/dps
                    break
                lo=hi
            active[j]=[(r,e,d) for r,e,d in stack if e>t and hp[j]>0]
        t0=t
        ev=events[t]
        if 'wither' in ev:
            for j,(a,z) in enumerate(passed):
                if a<=t<z and hp[j]>0: wither[j]=min(s.wither_cap,wither[j]+1)
                elif not active[j]: wither[j]=0
        if 'pulse' in ev:
            # Draw for all enemies, even out of range, to keep common-random comparisons.
            for j,(a,z) in enumerate(passed):
                q=rng.random()
                if not (a<=t<=z and hp[j]>0): continue
                multiplier=1.
                if s.assume_pulse_stacks:
                    prior=[z for z in added_by_pulses[j] if z>t-s.flammability_window]
                    multiplier+=len(prior)
                    added_by_pulses[j]=prior+[t]
                external=0.
                if math.isfinite(s.external_fire_hit_period):
                    # Deliberately assumes an independently demonstrated, regular eligible fire hit
                    # from t=0; not attributed to Radiance or assumed for any shipped character.
                    k=math.floor(t/s.external_fire_hit_period)
                    expired=-1 if t<s.flammability_window else math.floor((t-s.flammability_window)/s.external_fire_hit_period)
                    external=(k-expired)*s.external_fire_p_add
                threshold=s.p_model=='nonhit-threshold'
                if threshold:
                    prior=[v for v in added_by_pulses[j] if v>t-s.flammability_window]
                    count=1+len(prior)
                    added_by_pulses[j]=prior+[t]
                    qualifies=count*s.pulse_flammability*b.chance_mult+external+1.e-12>=s.flammability_gate
                    if qualifies and s.reset_flammability_on_success and (s.rule!='expiry' or not active[j]):
                        added_by_pulses[j]=[]
                else:
                    qualifies=q<min(1.,p*multiplier+external)
                if qualifies:
                    blinded=b.blind_rate is not None and s.blind_on<=t<s.blind_on+s.blind_for
                    add(j,t,b.blind_rate if blinded else b.rate,b.blind_duration if blinded else b.duration,'blind' if blinded else 'direct')
        if 'spread' in ev:
            # No same-tick chained spreads; no boss-only spread without another living mob.
            copies=[]
            for i,stack in enumerate(active):
                if stack and hp[i]>0:
                    r,e,d=max(stack)
                    for j in near[i]:
                        copies.append((j,r,e-t if s.spread_duration=='remaining' else d))
            for j,r,d in copies: add(j,t,r,d,'spread')
    survivors=sum(x>0 for x in hp)
    # Simple lower-bound routing proxy: count residual enemies, not actual navigation.
    penalty=s.detour_seconds*survivors
    return dict(kills=s.count-survivors,kill_fraction=(s.count-survivors)/s.count,
        centre_kill=killed[0],centre_first=first[0],avg_dps=damage/s.horizon,
        not_applied=sum(not math.isfinite(x) for x in first),backtrack_penalty=penalty,
        applied_blind=blinded_apps,direct_apps=direct_apps,spreads=spreads,
        travel_seconds=travel_seconds,kill_rate_penalized=(s.count-survivors)/(s.horizon+penalty),
        kills_per_route_s=(s.count-survivors)/(travel_seconds+penalty))

def measure(b,s,runs):
    obs=[simulate(b,s,i) for i in range(runs)]
    row=dict(build=b.name,scenario=s.name,model=s.p_model,runs=runs,p=k_chance(b,s),period=s.period,pulse_flammability=s.pulse_flammability if s.p_model=='nonhit-threshold' else '',hp_each=s.hp,radius=b.radius,vel=s.velocity*b.move_mult,res_fire=s.fire_res,res_chaos=s.chaos_res,rule=s.rule)
    for k in obs[0]:
        finite=[x[k] for x in obs if math.isfinite(x[k])]
        row[k]=statistics.mean(finite) if finite else ''
        if k in ('centre_kill','centre_first'): row[k+'_fraction']=len(finite)/runs
        if k=='kill_fraction': row['kill_fraction_mcse']=statistics.stdev(finite)/math.sqrt(runs) if runs>1 else 0.
    return row

def load_baseline(path, include_all=False, movement=None):
    import json
    chosen={'F00','J_bal_fast_1_4_0','J_bal_fast_1_7_0','Width27','J_deep_fast_1_4_0','TX_fast_fast','TX_long_long','G000_reactive_short','G005_reactive_long'}
    with open(path) as f:
        for r in csv.DictReader(f):
            if not include_all and r['id'] not in chosen: continue
            m=json.loads(r.get('mechanics') or '{}').get('blind',{})
            move=(movement or {}).get(r['id'],float(r.get('move') or 1.269)/1.269)
            element=r.get('dmg_type') or 'chaos'
            # Rates are already mitigation-adjusted via the same v2.7 reference enemy.
            # Zero event resistance in examples means no delta to that reference.
            yield Build(r['id'],float(r['Light_active']),float(r['duration']),float(r['radius']),move_mult=move,dmg_type=element,
                    blind_rate=m.get('external_light'),blind_duration=m.get('duration'),reference_res=0.)

def scenarios():
    for base in (Scenario('pack_short',175000,12,2.75,4.75,5.5,1,.6,8),
                 Scenario('dense_medium',350000,18,3,4,3,1,.6,10),
                 Scenario('rare_medium',1600000,1,0,0,2,1,.4,12),
                 Scenario('boss_dwell',4500000,1,0,0,0,1,.3,20)):
        for period in (.6,1.5,3.,5.):
            for amount in (.1,.2,.35,.55):
                for friction in (0.,.30):
                    yield replace(base,name=base.name+f'_t{period:g}_m{amount:g}_r{friction:g}',period=period,p_model='nonhit-threshold',pulse_flammability=amount,fire_res=friction,chaos_res=friction)
            # Sensitivity control only: unknown missed checks / interrupted contact.
            for p in (.15,.45,.85):
                yield replace(base,name=base.name+f'_contact_loss_t{period:g}_p{p:g}',period=period,p0=p)
    root=Scenario('stress',850000,10,2,3,2,1.5,.45,12,p_model='nonhit-threshold',blind_on=1.5,blind_for=4)
    for rule in ('strongest','expiry'):
        for spread in ('remaining','refresh'):
            yield replace(root,name='stress_'+rule+'_'+spread,rule=rule,spread_duration=spread)
    yield replace(root,name='hypothesis_threshold_reset',reset_flammability_on_success=True)
    yield replace(root,name='hypothesis_pulse_stacks_Bernoulli_control',p_model='effective',assume_pulse_stacks=True)
    yield replace(root,name='hypothesis_external_eligible_fire_hits',external_fire_hit_period=1.,external_fire_p_add=.05)
    for damage_ratio in (.05,.5,1.,3.):
        yield replace(root,name='threshold_'+str(damage_ratio),p_model='threshold-linear',fire_roll=damage_ratio)

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument('profiles');ap.add_argument('output');ap.add_argument('--runs',type=int,default=128);ap.add_argument('--all',action='store_true');ap.add_argument('--movement-native-log',action='append',default=[])
    args=ap.parse_args()
    if args.runs<2: ap.error('need at least 2 repetitions')
    import json
    move_profiles={}
    for path in args.movement_native_log:
        with open(path) as f:
            for line in f:
                if line.startswith('REOPEN24\t'):
                    r=json.loads(line.split('\t',1)[1]);move_profiles[r['id']]=r['move']/1.269
    builds=list(load_baseline(args.profiles,args.all,move_profiles))
    with open(args.output,'w',newline='') as f:
        w=None
        for b in builds:
            for s in scenarios():
                if s.name.startswith('stress'):
                    vals=(b,replace(b,name=b.name+'+assumed-spread',spread_radius=2.5),
                          replace(b,name=b.name+'+assumed-50%-chance',chance_mult=1.5),
                          replace(b,name=b.name+'+assumed-10%-move',move_mult=1.1),
                          replace(b,name=b.name+'+assumed-curse-wither',despair=.15,wither_per_stack=.05))
                else: vals=(b,)
                for c in vals:
                    t=replace(s,despair_on=True,wither_interval=1.5,wither_cap=10) if c.despair else s
                    row=measure(c,t,args.runs)
                    if w is None: w=csv.DictWriter(f,fieldnames=row);w.writeheader()
                    w.writerow(row)
if __name__=='__main__':main()
