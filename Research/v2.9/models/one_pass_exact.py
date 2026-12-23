#!/usr/bin/env python3
"""Exact uniform phase for one isolated non-hit payoff, with deterministic geometry.
Not client evidence: stationary targets and straight walk, no refresh, spread or curses.
"""
import argparse,csv,itertools,math
from dataclasses import dataclass

WINDOWS=(.5,1,2,3,5)

@dataclass(frozen=True)
class Build:
    id:str
    dps:float
    duration:float
    radius:float
    speed:float  # native movement multiplier, not m/s
    chip:float  # scenario response multiplier, NOT native chance
    depleted:float
    regen:float
    status:str

def clip(x,low,high):
    return min(high,max(low,x))

def integrate(t,a,b,d):
    # Integral of clip(t-s,0,d) ds for uniform phase s in [a,b].
    # Split the full-damage and linear ramp intervals, avoiding subtractive cancellation.
    full=max(0,min(b,t-d)-a)
    left=max(a,t-d);right=min(b,t)
    return full*d+max(0,right-left)*max(0,t-(left+right)/2)

def calc(q,off,hp,tau,chip,walk=6.,ttl=8.,threshold=.5):
    if min(q.duration,q.radius,q.speed,q.chip,hp,tau,chip,walk,ttl,threshold)<=0 or q.dps<0:
        raise ValueError('positive inputs required')
    if abs(off)>=q.radius:
        return 0,0,0,None,0,tuple(0. for _ in WINDOWS)
    contact=2*math.sqrt(q.radius**2-off**2)/(walk*q.speed)
    n=math.ceil(threshold/(chip*q.chip)-1e-12)
    a=(n-1)*tau
    b=min(n*tau,contact)
    if a>=ttl or b<=a:
        return contact,0,0,None,0,tuple(0. for _ in WINDOWS)
    p=clip((b-a)/tau,0,1)
    hs=hp/q.dps if q.dps else math.inf
    possible=hs<=q.duration
    early=clip((min(b,contact-hs)-a)/tau,0,p) if possible else 0.
    d=tuple(q.dps*integrate(t,a,b,q.duration)/tau for t in WINDOWS)
    return contact,p,p if possible else 0.,(a+b)/2,early,d

def models():
    # Offsets in metres across stationary targets; synthetic scenario X-axis is not a real pack.
    packs={'core':(0,.4,.8,1.2,1.6,2.),'broad':(0,1,2,3,3.5,4,4.5,5.),'edge':(2.5,3,3.25,3.5,3.75,4,4.25,4.5,5.)}
    return itertools.product((.4,.6,1.,1.5,2.5),(.1,.18,.24,.31,.40,.50),(175_000,350_000,750_000,1_600_000),packs.items())

def run(profiles,out):
    with open(profiles,newline='',encoding='utf-8-sig') as f:
        builds=[Build(r['id'],float(r['dps']),float(r['duration']),float(r['radius']),float(r['speed']),
          float(r['chip']),float(r['depleted']),float(r['regen']),r['status']) for r in csv.DictReader(f)]
    fields=['id','status','period_hypothesis_s','base_chip_hypothesis','hp_hypothesis','pack','mean_contact_s',
            'p_ignite_any','p_one_pass_eventual_kill','p_kill_before_exit','mean_ignite_delay_s_given_success',
            *[f'expected_damage_by_{z:g}s_from_entry' for z in WINDOWS]]
    with open(out,'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(fields)
        for tau,chip,hp,(name,offsets) in models():
            for q in builds:
                results=[calc(q,off,hp,tau,chip) for off in offsets]
                delay=sum(x[1]*(x[3] or 0) for x in results)
                p=sum(x[1] for x in results)
                mean=lambda i:sum(x[i] for x in results)/len(results)
                w.writerow([q.id,q.status,tau,chip,hp,name,mean(0),mean(1),mean(2),mean(4),
                    delay/p if p else '',*[sum(x[5][i] for x in results)/len(results) for i in range(len(WINDOWS))]])

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('profiles');p.add_argument('out')
    a=p.parse_args();run(a.profiles,a.out)
