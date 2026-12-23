#!/usr/bin/env python3
"""PoE2 Radiance: falsifiable sensitivity model (not a simulated game client).

Use one check phase per geometry trial, never PoB's faux-hit % as a chance.
All default paths are hypothetical metres/seconds; attacks, obstacles, sprint
interrupts, steering and live cadence are not inferred. Damage is capped at the
hypothetical target's HP. No external Ignite/direct damage or competing dots
are added, even when an explicit outside source is permitted to add a stack.
"""
from dataclasses import dataclass
from itertools import product
import csv, math, random, statistics
from pathlib import Path

WINDOWS=(.5,1.,2.,3.,5.)
BASELINES=('F00','Width27','V28_Deep_widequick_reg25_gs2','V28_Deep_room_reg25_gs2',
    'DeepWidth28_2_2_triple','Width28_2_2_triple','W_DnFerWalk_all','V28_PEAK_Neutral','SixP_LONG_DnFerSL_o2n6')
MODES=('window','reset-on-exit','leaky','external-only')
EPS=1.e-10

@dataclass(frozen=True)
class Build:
    name:str
    rate:float
    duration:float
    radius:float
    move:float=1.269
    chip_mult:float=1.
    spread_radius:float=0.
    spread_interval:float=.5 # See GGG: separate spread cadence, never treated as a Radiance check rate.
    damage_type:str='chaos'
    scope:str='candidate'

@dataclass(frozen=True)
class Scenario:
    label:str
    hp:float
    period:float
    chip:float
    speed:float=0.
    width:float=4.5
    length:float=2.8
    count:int=1
    target_threshold:float=1.
    fire_coeff:float=1. # Pre-mitigation default. <1 is deliberately unverified alternative.
    dot_mult:float=1.   # Modifier relative to the already-mitigated reference rate.
    mode:str='window'
    expiry:float=8.
    half_life:float=2.
    gate:float=.5
    repeat:bool=False
    repeat_pause:float=.8
    reapply:str='strongest' # strongest repeat refresh, expiry only, or first-only.
    reset_after_ignite:bool=False
    external_hit_times:tuple=()
    external_chip:float=0.
    exposure:float|None=None # for exact single contact experiment in seconds.
    anchor:float=6.
    horizon:float=25.
    spread:bool=False

def validate(b,s):
    if not (b.duration>0 and b.rate>0 and b.radius>0 and b.move>0 and b.chip_mult>=0 and b.spread_radius>=0 and b.spread_interval>0 and b.damage_type in ('fire','chaos')):
        raise ValueError('invalid build')
    if not (s.hp>0 and s.count>0 and s.period>0 and s.horizon>0 and s.gate>0 and s.expiry>0 and s.half_life>0 and s.target_threshold>0 and s.speed>=0 and s.dot_mult>=0 and s.chip>=0 and s.external_chip>=0 and s.anchor>=b.radius and s.repeat_pause>=0):
        raise ValueError('invalid scenario')
    if s.exposure is not None and not (0<s.exposure<=s.horizon):raise ValueError('invalid explicit exposure')
    if s.mode not in MODES or s.reapply not in ('strongest','expiry','first-only'):
        raise ValueError('unknown scenario model')

def first_checks(chip,gate=.5,period=1.,expiry=8.):
    """Exact minimum checks for infinite uninterrupted contact, rolling window."""
    if chip<=0:return math.inf
    n=max(1,math.ceil((gate-EPS)/chip))
    return n if (n-1)*period<expiry-EPS else math.inf

def contact_cdf(t,chip,period,gate=.5,expiry=8.):
    """For contact beginning at uniform global phase, uninterrupted until t."""
    n=first_checks(chip,gate,period,expiry)
    return min(1.,max(0.,t/period-(n-1))) if math.isfinite(n) else 0.

def intervals(radius,velocity,x,y,z,pause,horizon,repeat=False,exposure=None):
    if exposure is not None:
        return [(0.,exposure),*( [(exposure+pause,2*exposure+pause)] if repeat else [] )]
    if not velocity:
        return [(0.,horizon)] if math.hypot(x,y)<radius else []
    if abs(y)>=radius:return []
    chord=math.sqrt(radius*radius-y*y)
    ret=[((x+z-chord)/velocity,(x+z+chord)/velocity)]
    if repeat:
        start=2*z/velocity+pause
        ret.append((start+(z-x-chord)/velocity,start+(z-x+chord)/velocity))
    return ret

def simulate(b:Build,s:Scenario,seed:int,phase=None):
    validate(b,s)
    rng=random.Random(seed)
    phase=rng.random()*s.period if phase is None else phase
    assert 0<=phase<s.period
    xy=[(0.,0.)]+[(rng.uniform(-s.length,s.length),rng.uniform(-s.width,s.width)) for _ in range(s.count-1)]
    v=s.speed*b.move/1.269
    z=s.anchor+s.length
    contacts=[intervals(b.radius,v,x,y,z,s.repeat_pause,s.horizon,s.repeat,s.exposure) for x,y in xy]
    area_end=max((e for seq in contacts for _,e in seq),default=0.)
    route_time=(2*z/v)*(2 if s.repeat else 1)+(s.repeat_pause if s.repeat else 0.) if v else area_end
    route_time=max(min(s.horizon,route_time),EPS)
    events={}
    def at(t,typ,arg=None):
        if 0<=t<=s.horizon: events.setdefault(t,[]).append((typ,arg))
    for i in range(int((s.horizon-phase)/s.period)+1): at(phase+i*s.period,3)
    if s.spread and b.spread_radius>0:
        for i in range(1,int(s.horizon/b.spread_interval)+1): at(i*b.spread_interval,4)
    for t in s.external_hit_times: at(t,2)
    for j,seq in enumerate(contacts):
        for a,e in seq:
            at(a,1,j);at(e,0,j)
    at(s.horizon,5)
    chip=s.chip*b.chip_mult*s.fire_coeff/s.target_threshold
    external_chip=s.external_chip/s.target_threshold
    # note: expire stacks individually (documented). reset/leaky alternative tracks unknown Radiance implementation.
    contrib=[[] for _ in xy];active=[-1. for _ in xy];active_from=[math.inf for _ in xy]
    first=[math.inf for _ in xy]; kill=[math.inf for _ in xy]; entered=[False]*s.count
    spans=[[] for _ in xy]
    hp=[s.hp]*s.count; direct_n=spread_n=0
    rates=b.rate*s.dot_mult
    nearby=[[j for j,(xx,yy) in enumerate(xy) if i!=j and math.hypot(x-xx,y-yy)<=b.spread_radius]
            for i,(x,y) in enumerate(xy)] if s.spread and b.spread_radius>0 else []
    def ignite(j,t,d,spread=False):
        nonlocal direct_n,spread_n
        if d<=0 or hp[j]<=0 or active[j]>=t+d-EPS:return
        if s.reapply=='first-only' and math.isfinite(first[j]):return
        if active[j]>t and s.reapply=='expiry':return
        if not math.isfinite(first[j]):first[j]=t
        if active[j]<=t:active_from[j]=t
        active[j]=t+d
        if spread:spread_n+=1
        else:direct_n+=1
        if s.reset_after_ignite:contrib[j]=[]
    t0=0.
    for t,ev in sorted(events.items()):
        for j,end in enumerate(active):
            cut=min(end,t)
            if hp[j]<=0 or cut<=t0 or rates<=0:continue
            burn=min(hp[j],rates*(cut-t0))
            hp[j]-=burn
            finish=t0+burn/rates
            spans[j].append((t0,finish))
            if hp[j]<=EPS: hp[j]=0.;kill[j]=finish
        t0=t
        for typ,j in sorted(ev):
            if typ==0:
                entered[j]=False
                if s.mode=='reset-on-exit':contrib[j]=[]
            elif typ==1:entered[j]=True
            elif typ==2:
                for k,yes in enumerate(entered):
                    if yes and hp[k]>0 and external_chip>0:contrib[k].append((t,external_chip))
            elif typ==3:
                for k,yes in enumerate(entered):
                    if not yes or hp[k]<=0:continue
                    stack=contrib[k]=[(u,m) for u,m in contrib[k] if t-u<s.expiry-EPS]
                    if chip>0 and s.mode!='external-only':stack.append((t,chip))
                    amount=sum(m*(2**(-(t-u)/s.half_life) if s.mode=='leaky' else 1.) for u,m in stack)
                    if amount+EPS>=s.gate:ignite(k,t,b.duration)
            elif typ==4:
                copied=[(j,active[i]-t) for i,near in enumerate(nearby) if hp[i]>0 and active[i]>t for j in near]
                for k,d in copied:ignite(k,t,d,True)

    def sum_damage(j,anchor,w):
        return max(0.,rates*sum(max(0.,min(hi,anchor+w)-max(lo,anchor)) for lo,hi in spans[j])) if math.isfinite(anchor) else 0.
    first_pass=[seq[0][0] if seq else math.inf for seq in contacts]
    pass_exit=[seq[0][1] if seq else -math.inf for seq in contacts]
    first_delay=[x-entry if math.isfinite(x) and math.isfinite(entry) else math.inf for x,entry in zip(first,first_pass)]
    relative_kill=[x-entry if math.isfinite(x) and math.isfinite(entry) else math.inf for x,entry in zip(kill,first_pass)]
    alive_for_first=[entry<=f<=e and math.isfinite(f) for entry,e,f in zip(first_pass,pass_exit,first)]
    kills=sum(h<=0 for h in hp)
    contacted=sum(math.isfinite(e) for e in first_pass)
    d=dict(kill_fraction=kills/s.count, applied_fraction=sum(math.isfinite(x) for x in first)/s.count,
      contact_fraction=contacted/s.count,first_pass_applied_fraction=sum(alive_for_first)/s.count,
      first_pass_kill_fraction=(kills/s.count if not s.repeat else math.nan),
      centre_contact=(contacts[0][0][1]-contacts[0][0][0] if contacts[0] else 0.),
      centre_first_delay=first_delay[0], centre_ttk_entry=relative_kill[0], centre_ttk_engage=kill[0],
      conditional_pack_first_delay=(statistics.mean(x for x in first_delay if math.isfinite(x)) if any(math.isfinite(x) for x in first_delay) else math.inf),
      median_pack_first_delay=(statistics.median(x for x in first_delay if math.isfinite(x)) if any(math.isfinite(x) for x in first_delay) else math.inf),
      direct_applications=direct_n,spread_applications=spread_n,route_seconds=route_time,kills_per_route_second=kills/route_time,
      damage_over_horizon=sum(s.hp-h for h in hp),uncontacted_spread_kills=sum(h<=0 and not math.isfinite(e) for h,e in zip(hp,first_pass)))
    for w in WINDOWS:
        win=str(w).replace('.','p')
        d['center_enter_'+win]=sum_damage(0,first_pass[0],w)
        d['center_after_apply_'+win]=sum_damage(0,first[0],w) if math.isfinite(first[0]) else math.nan
        d['pack_enter_'+win]=sum(sum_damage(j,e,w) for j,e in enumerate(first_pass))/s.count
        d['pack_entry_kill_fraction_'+win]=sum(x<=w for x in relative_kill)/s.count
    return d

def measure(b,s,runs):
    data=[simulate(b,s,i) for i in range(runs)]
    row=dict(build=b.name,scope=b.scope,case=s.label,mode=s.mode,cadence_s=s.period,base_chip=s.chip,
      actual_scenario_chip=s.chip*b.chip_mult*s.fire_coeff/s.target_threshold,threshold_mult=s.target_threshold,
      source_fire_mult=s.fire_coeff,dot_mult=s.dot_mult,speed=s.speed*b.move/1.269,route_size=s.count,hp_each=s.hp,
      radius=b.radius,rate=b.rate,duration=b.duration,full_ignite=b.rate*b.duration*s.dot_mult,
      repeat=s.repeat,reapply=s.reapply,reset_after_ignite=s.reset_after_ignite,runs=runs)
    for key in data[0]:
        seq=[x[key] for x in data if math.isfinite(x[key])]
        row[key]=statistics.mean(seq) if seq else ''
        if key in ('centre_first_delay','centre_ttk_entry','centre_ttk_engage','kill_fraction','first_pass_applied_fraction'):
            row[key+'_sample_fraction']=len(seq)/runs
            row[key+'_mcse']=statistics.stdev(seq)/math.sqrt(len(seq)) if len(seq)>1 else 0.
    for w in WINDOWS:
        row['first_full_after_'+str(w).replace('.','p')]=b.rate*min(w,b.duration)*s.dot_mult
    return row

def end_cases():
    for chip,tx in product((.12,.20,.24,.27,.35,.52),(.4,.8,1.2)):
        yield Scenario('short_pack',175_000,tx,chip,speed=5.5,count=12,horizon=12)
    for chip,tx,thr in product((.20,.35),(.6,1.2),(1.,1.5,2.)):
        yield Scenario('durable_pack',600_000,tx,chip,speed=3.3,count=8,width=3.75,horizon=14,target_threshold=thr)
    for speed,tx,chip in product((4.,5.5,7.25,9.),(.6,1.2),(.2,.35)):
        yield Scenario('speed_test',220_000,tx,chip,speed=speed,count=12,width=5.,horizon=13)
    for tx,chip,thr in product((.6,1.2,2.5),(.24,.40),(1.,2.)):
        yield Scenario('stationary_target',1_500_000,tx,chip,target_threshold=thr, horizon=15)
    for mode,tx,chip in product(('window','reset-on-exit','leaky','external-only'),(.8,1.2),(.20,.35)):
        yield Scenario('two_visits',480_000,tx,chip,mode=mode,exposure=1.5,repeat=True,repeat_pause=2.,horizon=14,
              external_hit_times=(.1,4.1) if mode=='external-only' else (),external_chip=.3 if mode=='external-only' else 0.)
    for mode,fire,chaos in product(('window','leaky'),(1.,.6),(1.,.6)):
        yield Scenario('resistance_and_accumulation_sensitivity',480_000,.8,.27,mode=mode,exposure=2.5,fire_coeff=fire,dot_mult=chaos,horizon=12)
    for new in ('strongest','expiry','first-only'):
        yield Scenario('active_survival',4_500_000,.8,.27,exposure=12.,reapply=new,horizon=20)
    yield Scenario('reset_on_success',4_500_000,.8,.27,exposure=12.,reset_after_ignite=True,horizon=20)
    yield Scenario('adjacent_spread',240_000,.8,.27,width=6.,speed=5.5,count=12,horizon=12,spread=True)

def write_csv(out,rows):
    with open(out,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('candidates',type=Path);p.add_argument('out',type=Path);p.add_argument('--runs',default=64,type=int);p.add_argument('--geometry-lab',action='store_true');p.add_argument('--all',action='store_true')
    args=p.parse_args()
    with args.candidates.open() as f:
        rows=list(csv.DictReader(f))
    builds=[]
    for r in rows:
        if not args.all and r['id'] not in BASELINES:continue
        builds.append(Build(r['id'],float(r['Light_active']),float(r['duration']),float(r['radius']),float(r['move']),float(r.get('chip_mult') or 1.),float(r.get('spread_radius') or 0.),float(r.get('spread_interval') or .5),r.get('dmg_type') or 'chaos',r.get('scope') or 'research'))
    if args.geometry_lab:
        ref=next(b for b in builds if b.name=='V28_Deep_widequick_reg25_gs2')
        from dataclasses import replace
        builds.extend(replace(ref,name=f'geometry_only_{r:g}m',radius=r,scope='counterfactual geometry, not attainable gear assertion') for r in (3.7,4.,4.4,5.,5.4))
        builds.append(replace(ref,name='spread_geometry_only',spread_radius=2.,scope='counterfactual isolated spread; no actual qualifying build claim'))
    assert builds
    write_csv(args.out,[measure(b,s,args.runs) for b in builds for s in end_cases()])
