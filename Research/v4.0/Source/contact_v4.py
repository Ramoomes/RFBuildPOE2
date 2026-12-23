"""Exact random-phase scenario conditioned on a chosen threshold and cadence.

Not a client model: earliest eligible attempt k is a sensitivity input (not a
monster-class constant). Eligible trials have independent success probability p.
Ramps are target-side assumed damage-taken multipliers at explicit times. Equal
Ignites overlap as a max/union, never a sum. Stop application at contact exit.
"""
from math import floor, sqrt, isclose
import argparse
import csv
from pathlib import Path

def measure(active, duration, period, k, p, contact, horizon, ramp=((0.,1.),)):
    if not all(a>0 for a in (duration,period,horizon)) or not 0<=p<=1 or k<1 or contact<0 or active<0:
        raise ValueError('invalid scenario')
    if not ramp or ramp[0][0]!=0 or any(t<0 or d<0 for t,d in ramp) or any(a[0]>=b[0] for a,b in zip(ramp,ramp[1:])):
        raise ValueError('invalid ramp')
    cutoff=min(contact,horizon)
    # As phase varies, endpoints only reorder when a pulse/expiry hits a
    # static boundary. Between those cuts the integral is affine in phase.
    static={0.,horizon,cutoff,*[t for t,_ in ramp if t<horizon]}
    cuts=sorted({0.,period,*[round((t-off)%period,12) for t in static for off in (0.,duration)]})
    q=1-p
    total_t=total_d=total_P=total_first=0.
    for a,b in zip(cuts,cuts[1:]):
        if b-a<1e-10: continue
        phase=(a+b)/2
        w=(b-a)/period
        eligible=[phase+i*period for i in range(k-1,max(0,floor((cutoff-phase)/period)+1))]
        total_P+=w*(1-q**len(eligible))
        total_first+=w*sum(t*p*q**i for i,t in enumerate(eligible))
        events={0:[0,1.],horizon:[0,None]}
        for t,m in ramp:
            if t<horizon: events.setdefault(t,[0,None])[1]=m
        for t in eligible:
            events.setdefault(t,[0,None])[0]+=1
            events.setdefault(min(t+duration,horizon),[0,None])[0]-=1
        n=0;m=1.;prev=0.
        for t,(dn,mod) in sorted(events.items()):
            coverage=(1-q**n)*(t-prev)
            total_t+=w*coverage
            total_d+=w*coverage*active*m
            n+=dn; prev=t
            if mod is not None: m=mod
    return {'p_first':total_P,'mean_first_given_success':total_first/total_P if total_P else None,
            'expected_active_s':total_t,'expected_damage':total_d,'mean_dps_in_window':total_d/horizon}

def inputs(path):
    keys=('MP_F_M7','MP_L_M7','MP_S_M7','MPR_0','MPR_4')
    selected={}
    with open(path,newline='') as f:
        for r in csv.DictReader(f):
            if r['id'] in keys: selected[r['id']]=r
    assert set(selected)==set(keys)
    return selected

def run(previous,out):
    profiles=inputs(previous)
    # Explicit sensitivity classes, not calibrated values or live enemy HP.
    tiers=(('instant_control',1,1.),('mild_threshold',2,.8),('strong_threshold',3,.65),('late_threshold',5,.5))
    with open(out,'w',newline='') as f:
        w=csv.writer(f)
        w.writerow(('profile','target_damage_basis','scenario','cadence_s','eligible_pulse','p_after_gate','contact_s','horizon_s','ramp','speed_m_s','offset_m','radius_m','active_model','one_ignite_after_application','p_first','first_if_success_s','active_s','expected_damage','mean_dps'))
        for name,r in profiles.items():
            act,dur,rad=map(float,(r['model_applied'],r['duration'],r['radius']))
            for tag,k,p in tiers:
                for tau in (.5,.75,1.):
                    for speed,offset in ((None,None),(4.,1.2),(6.,1.2),(5.,3.75)):
                        c=30. if speed is None else 2*sqrt(max(0.,rad**2-offset**2))/speed
                        for horizon in (1.,2.,3.,5.,10.,30.):
                            for rname,ramp in [('neutral',((0.,1.),)),('hypothetical_target_ramp',((0.,1.),(2.,1.1),(4.,1.2),(6.,1.3)))]:
                                v=measure(act,dur,tau,k,p,c,horizon,ramp)
                                w.writerow([name,'historical_Pinnacle_MODEL',tag,tau,k,p,c,horizon,rname,speed,offset,rad,act,act*dur,*[v[x] for x in ('p_first','mean_first_given_success','expected_active_s','expected_damage','mean_dps_in_window')]])

def self_test():
    # Late gate: no eligible pulse in contact window, despite high active DPS.
    assert measure(10,4,1,3,1,1.9,10)['expected_damage']==0
    a=measure(10,4,1,2,1,1.5,10); assert isclose(a['p_first'],.5) and isclose(a['mean_first_given_success'],1.25) and isclose(a['expected_damage'],20)
    assert isclose(measure(10,4,1,1,1,10,10)['expected_damage'],95.)
    assert isclose(measure(10,4,1,1,1,10,10,((0,1),(2,2)))['expected_damage'],175.)
    assert measure(10,4,1,1,0,10,10)['expected_damage']==0
    # Independent Bernoulli analytic benchmark at k=1, observation until all ignites expire.
    from importlib.util import spec_from_file_location,module_from_spec
    k=Path(__file__).resolve().parents[2]/'v2.4/Method/contact_kernel.py'
    if k.exists():
        s=spec_from_file_location('previous',k); m=module_from_spec(s); s.loader.exec_module(m)
        for tau,p in ((.5,1.),(.75,.6),(1.3,.2),(2.,.75)):
            for d in (.16,1.2,3.4):
                c,P,hit,_=m.pass_total(1787,d,3.7,1.2,5,tau,p)
                x=measure(1787,d,tau,1,p,c,c+d+1)
                assert isclose(x['p_first'],P,abs_tol=1e-10)
                assert isclose(x['expected_damage'],hit,abs_tol=1e-7)

if __name__=='__main__':
    q=argparse.ArgumentParser(description=__doc__)
    q.add_argument('previous',nargs='?');q.add_argument('out',nargs='?')
    a=q.parse_args();self_test()
    if a.previous and a.out:run(a.previous,a.out)
    print('contact v4: analytic and regression checks passed')
