#!/usr/bin/env python3
"""Periodic-check/random-phase scenario model. Does not estimate client cadence."""
from math import floor, ceil, sqrt, isclose
from pathlib import Path
import argparse,csv,random
INTERVALS=(.25,.5,1,2,3,4,6,8)
def cdf(u, tau, p):
    if u<=0:return 0
    x=u/tau;n=floor(x)
    return 1-(1-p)**n*(1-p*(x-n))
def integ_cdf(m,tau,p):
    if m<=0 or p==0:return 0.
    x=m/tau;n=floor(x);z=x-n;q=1-p
    return m-tau*((1-p/2)*(1-q**n)/p+q**n*(z-p*z*z/2))
def expiry_gated(active,duration,tau,p):
    """Expiry-tick eligible, first next check never simultaneous with application."""
    return 0. if p==0 else active*duration/(tau*(max(1,ceil(duration/tau-1e-12))+(1-p)/p))
def chord(radius,offset,speed):
    if radius<=0 or speed<=0: return 0.
    return 2*sqrt(max(0,radius*radius-offset*offset))/speed
def pass_total(active,duration,radius,offset,speed,tau,p):
    c=chord(radius,offset,speed)
    m,M=min(c,duration),max(c,duration)
    hit=cdf(c,tau,p)
    if m<=0:return c,hit,0.,0.
    # Strongest equal-magnitude ongoing Ignite; no additive copies.
    copy=active*(2*integ_cdf(m,tau,p)+(M-m)*cdf(m,tau,p))
    once=active*duration*hit
    return c,hit,copy,once
def integrate_strongest(applications, end=None):
    """List of (start,duration,active): live max, not sum. This is coexistence scenario."""
    parts=[(a,a+d,s) for a,d,s in applications if d>0 and s>=0]
    cut=sorted(set(z for a,b,s in parts for z in (a,b) if end is None or z<end)|({end} if end is not None else set()))
    return sum((b-a)*max((s for st,en,s in parts if st<=a<en),default=0) for a,b in zip(cut,cut[1:]))
def test():
    assert isclose(chord(3.7,1.2,5),1.4)
    assert abs(cdf(1.4,2,.5)-.35)<1e-14
    assert integrate_strongest([(0,5,10),(1,2,20)])==70
    assert integrate_strongest([(0,5,10),(1,2,20)],end=3)==50
    rng=random.Random(231)
    for i in range(30):
        t=rng.uniform(.25,4);p=rng.uniform(.05,1);d=rng.uniform(.3,10);r=rng.uniform(2,5);b=rng.uniform(0,2)
        C,P,exact,_=pass_total(1,d,r,b,5,t,p)
        # Independent numerical integral of the probability of active biggest stack.
        h=(C+d)/10000
        brute=sum(cdf(max(0,min(C,(i+.5)*h)-max(0,(i+.5)*h-d)),t,p)*h for i in range(10000))
        assert isclose(exact,brute,abs_tol=2e-6)
    c,P,D,O=pass_total(620653.101354,4.9276859504132,3.7,1.2,5,2,.5)
    assert isclose(D,1070434.14,abs_tol=2),D
    assert O<=D+1e-8
def run(inputs,out):
    with open(inputs,encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
    with open(out,'w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['id','evidence','active','duration','radius','full_ignite',*[f'guaranteed_{g:g}s' for g in INTERVALS],'check_period','chance_each','b_m','speed_m_s','contact_s','p_any','stationary_with_misses','stationary_if_expiry_gated','pass_equal_refresh_tail','pass_at_most_one_tail'])
        for r in rows:
            a,d,rad=map(float,(r['active'],r['duration'],r['radius']))
            for tau,p in [(0.5,1),(1,.5),(2,.5),(4,.25),(6,1)]:
                for b,s in [(0,5),(1.2,5),(2.4,5),(3.2,6)]:
                    C,P,total,once=pass_total(a,d,rad,b,s,tau,p)
                    w.writerow([r['id'],r['evidence'],a,d,rad,a*d,*[round(a*min(1,d/T),3) for T in INTERVALS],tau,p,b,s,C,P,a*cdf(d,tau,p),expiry_gated(a,d,tau,p),total,once])
if __name__=='__main__':
    q=argparse.ArgumentParser(__doc__);q.add_argument('inputs',nargs='?');q.add_argument('output',nargs='?');a=q.parse_args()
    test()
    if a.inputs: run(a.inputs,a.output)
    print("contact model checks: PASS")
