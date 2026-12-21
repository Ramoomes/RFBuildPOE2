#!/usr/bin/env python3
"""Discrete charge/energy/frequency bounds. Game cadence is never inferred."""
import argparse,csv,hashlib,io,itertools,json,math,sys,zipfile
from collections import defaultdict
from fractions import Fraction as F
from pathlib import Path
from xml.etree import ElementTree as ET
D=Path(__file__).resolve().parent
def emit(name,rows):
    with (D/name).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def DP(n,cost,gain,th,p):
    # integer hundredths of energy; single socketed spell; unused overshoot is not retained.
    states={(0,0):1.0}
    for _ in range(n):
        nex=defaultdict(float)
        for (energy,casts),prob in states.items():
            a=energy+cost*gain
            if a<th:
                nex[a,casts]+=prob
                continue
            if p: nex[th//2,casts+1]+=p*prob
            if p<1: nex[0,casts+1]+=(1-p)*prob
        states=nex
    assert abs(sum(states.values())-1)<1e-10
    return sum(c*w for (_,c),w in states.items()),min(c for _,c in states),max(c for _,c in states)
def spend(period,span,cap,cost,start,regen):
    q=F(start);last=0;n=0
    for t in range(period,span+1,period) if period else ():
        q=min(cap,q+(t-last)*regen);last=t
        if q>=cost: q-=cost;n+=1
    assert n*cost<=start+span*regen
    return n
def run(zpath):
    z=zipfile.ZipFile(zpath);logs={}
    for engine in ['engine','dev']:
        key='Research/v3.0/Proof/Bijou_'+engine+'.log'
        data=z.read(key)
        logs[engine]=[json.loads(l.split('\t',1)[1]) for l in data.decode().splitlines() if l.startswith('BIJOU30\t')]
    assert logs['engine']==logs['dev']
    low={r['skill']:r for r in logs['engine'] if r['chargeRateAssumption']==.26 and r['skill'] in ('EmberFusilladePlayer','FirestormPlayer','FrostBombPlayer')}
    assert math.isclose(low['FirestormPlayer']['Speed'],.26*2/90) and math.isclose(low['EmberFusilladePlayer']['Speed'],.02)
    archived=[{k:r.get(k) for k in ['name','skill','chargeRateAssumption','AverageHit','ManaCost','ManaRegen','ManaUnreserved','Speed','Life','TotalEHP','PhysicalMaximumHitTaken','LifeRegenRecovery','SpiritUnreserved','FireResist','ColdResist','LightningResist','ChaosResist']} for r in logs['engine']]
    emit('Archived_Cross_Engine.csv',archived)
    rows=[]
    # Single Stone case C15/Q40/3s is a worked charge basis; actual displayed values must match.
    # 8 or 20 s between externally qualifying non-overlapping stun events; never implied by self-hit.
    for start,rate,period,horizon,threshold,inc,p in itertools.product([0,40],[F(0),F(26,100),F(855,1000)],[0,8,20],[60,180],[40,70,80,90,140],[30,57,65,75,92,102],[0,.35]):
        cap=40;cost=15
        n=spend(period,horizon,cap,cost,start,rate)
        mu,mn,mx=DP(n,cost,2*(100+inc),threshold*100,p)
        if not n:assert mu==mn==mx==0
        # Conservation expectation: the mean of payouts on completed triggers is p*T/2.
        mean_energy_bound=n*cost*(2*(1+inc/100))/(threshold*(1-p/2))
        assert mu<=mean_energy_bound+1e-9 and mx<=n and mu>=mn-1e-9
        rows.append(dict(start_charges=start,regen_assumed_per_s=float(rate),eligible_event_period_s=period,horizon_s=horizon,threshold=threshold,inc_energy_pct=inc,refund_chance=p,paid_uses=n,charges_spent=n*cost,expected_casts=round(mu,8),min_casts=mn,max_casts=mx,mean_casts_per_s=round(mu/horizon,8),expected_energy_only_upper=round(mean_energy_bound,8),evidence='MODEL scripted stun events; no kills/no adds; target present; mana not limiting in model'))
    emit('Retention_Grid.csv',rows)
    # Threshold crossing regression, prevention of perpetual casts, free-use limit, small-hand enumeration.
    assert DP(2,15,260,7000,0)==(1.,1,1)
    ex=DP(3,15,260,7000,.35);assert abs(ex[0]-1.35)<1e-9 and ex[1:]==(1,2)
    assert DP(100,0,260,7000,.35)==(0.,0,0)
    assert DP(20,15,350,2600,.35)[0]>19.999999 and DP(20,15,350,2600,0)[0]==20
    matched={}
    for r in rows:
        k=tuple(r[x] for x in ('start_charges','regen_assumed_per_s','eligible_event_period_s','horizon_s','threshold','inc_energy_pct'))
        matched.setdefault(k,[]).append(r)
    delta=[dict(scenario='|'.join(map(str,k)),baseline_casts=a[0]['expected_casts'],retention_casts=a[1]['expected_casts'],delta_casts=round(a[1]['expected_casts']-a[0]['expected_casts'],8)) for k,a in matched.items()]
    emit('Refund_Paired.csv',delta)
    # Same historical raw damage baselines, plus zero-contact new negative controls.
    by=list(csv.DictReader(io.StringIO(z.read('Proof/Synergies/automatic_sensitivities.csv').decode())))
    cold=[x for x in by if x['fixture']=='E30_Byrnabas_Cold_Linked'];assert len(cold)==4
    cost=17108 # approximate model-active loss versus chosen historical Deep; compare only conditional on same active uptime
    bounds=[]
    for q in [0,.25,.5,.75,1]:
        hit=float(cold[0]['native_per_hit'])
        dps=hit/.2*q
        bounds.append(dict(source='Byrnabas Cold L20 three-linked historical fixture',contact_fraction=q,independent_hits_s=5*q,conditional_independent_dps=round(dps,3),radiance_active_lost_approx=cost,delta_if_baseline_and_swap_ignites_active=round(dps-cost,3),no_enemy_hit_required=True,note='single target; no double Ignite; one tornado in coverage; no add; not LIVE'))
    emit('Byrnabas_Net_Controls.csv',bounds)
    summary=dict(scenarios=len(rows),paired=len(delta),gain_pairs=sum(r['delta_casts']>0 for r in delta),unchanged_pairs=sum(r['delta_casts']==0 for r in delta),archived_native_rows=len(archived),archived_engines_equal=True,finite_checks='PASS',current_native='see separate replays; archived log replay is not new native',live=False)
    (D/'Model_Checks.json').write_text(json.dumps(summary,indent=2)+'\n');print(summary)
if __name__=='__main__':run(sys.argv[1])

