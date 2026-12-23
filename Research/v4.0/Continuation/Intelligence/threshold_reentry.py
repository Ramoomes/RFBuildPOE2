"""Scenario only, never estimates server cadence, actual flammability or real map speed.
Two passes and asymmetric packets deliberately extend the 05:44 fixed-contact checkpoint.
Only one target, no spread, initial Wither/Flammability zero. Common global pulse phase.
"""
import csv, math, sys
from pathlib import Path
from statistics import mean
from dataclasses import dataclass
from itertools import product
THRESHOLD=50.; LIFETIME=8.; EPS=1e-11
@dataclass(frozen=True)
class S:
    key: str
    windows: tuple
    tau: float
    gain: tuple
    H: float
    duration: float=1.7565055762082
    dps: float=827158.824492
    initial: tuple=() # (application time <= 0, amount), not used in headline examples
def simulate(s,phase):
    packets=list(s.initial); first=None; burn_ranges=[]
    n=0
    for j in range(max(0,math.ceil((s.H-phase)/s.tau))):
        t=phase+j*s.tau
        if not any(start<=t<end for start,end in s.windows):continue
        # Half-open stack lifetime: if exactly coincident with expiry, old removed first.
        # Game boundary/tick ordering is unmeasured; so the equality example is not used.
        packets=[(ti,gi) for ti,gi in packets if t-ti<LIFETIME-EPS]
        packets.append((t,s.gain[n%len(s.gain)])); n+=1
        if sum(gi for ti,gi in packets)+EPS < THRESHOLD:continue
        if first is None:first=t
        stop=min(s.H,t+s.duration)
        if burn_ranges and burn_ranges[-1][1]>=t:burn_ranges[-1]=(burn_ranges[-1][0],stop)
        else:burn_ranges.append((t,stop))
    occupancy=sum(b-a for a,b in burn_ranges)
    return first,occupancy
def exact(s):
    # Conditional on fixed in-zone events, order and counts are unchanged as phase varies:
    # mean use midpoint of intervals in which the clipped occupied time is affine.
    bounds={0,s.tau}
    for t in [s.H,s.H-s.duration,*[x for w in s.windows for x in w],*[x+LIFETIME for x,_ in s.initial]]:
        z=round(t%s.tau,12)
        if EPS<z<s.tau-EPS:bounds.add(z)
    P=T=F=0.
    cut=sorted(bounds)
    for a,b in zip(cut,cut[1:]):
        first,occ=simulate(s,(a+b)/2); w=(b-a)/s.tau
        if first is not None:P+=w;F+=w*first
        T+=w*occ
    return P,None if P==0 else F/P,T,T*s.dps
def oracle(s,N=500):
    # Independent per-pulse retained sum from the full history; union separated by
    # direct minima of intervals, not the production queue/event implementation.
    obs=[]
    for i in range(N):
        phase=(i+.5)/N*s.tau
        times=[phase+j*s.tau for j in range(math.ceil(s.H/s.tau)+1)]
        times=[t for t in times if t<s.H and any(a<=t<b for a,b in s.windows)]
        hist=list(s.initial);ok=[]
        for j,t in enumerate(times):
            hist.append((t,s.gain[j%len(s.gain)]))
            if sum(g for u,g in hist if t-LIFETIME+EPS<u<=t)+EPS>=THRESHOLD:ok.append(t)
        burn=sum(min(s.duration,(ok[j+1] if j+1<len(ok) else s.H)-t,s.H-t) for j,t in enumerate(ok))
        obs.append((ok[0] if ok else None,burn))
    P=sum(t is not None for t,_ in obs)/N
    return P,mean(b for _,b in obs)
def run(out):
    rows=[]
    fixtures={'fast_37':(3.7,827158.824492,1.7565055762082),
              'radius_38':(3.8,786214.43433,1.7830188679245),
              'radius_41':(4.1,699881.972985,1.7830188679245)}
    def push(s,meta):
        P,t,occ,damage=exact(s); p2,occ2=oracle(s)
        assert abs(P-p2)<.0021 and abs(occ-occ2)<.012,(s,P,p2,occ,occ2)
        rows.append(dict(scenario=s.key,**meta,period_assumed_s=s.tau,
            packet_gains_assumed_pp='/'.join(f'{x:g}' for x in s.gain),contact_intervals_s=';'.join(f'{a:.6f}-{b:.6f}' for a,b in s.windows),
            horizon_s=s.H,probability_across_entry_phase=round(P,9),
            first_s_conditional=None if t is None else round(t,6),expected_active_s=round(occ,6),
            synthetic_damage_within_horizon=round(damage,3),in_game='UNMEASURED'))
    for f,(r,D,d) in fixtures.items():
        t=2*math.sqrt(r*r-1.2**2)/6
        for gain in [(17.,),(10.,25.,),(13.,14.,),(34.,),(12.5,)]:
            for gap in [None,2.,9.]:
                w=((0,t),) if gap is None else ((0,t),(t+gap,2*t+gap))
                push(S('single' if gap is None else 'return_'+str(int(gap))+'s',w,.5,gain,w[-1][1]+3,d,D),
                     dict(fixture=f,radius_m=r,speed_assumed_m_s=6,offset_assumed_m=1.2))
    assert len(rows)==45
    def near(a,b):assert abs(a-b)<1e-8,(a,b)
    for gap,want in [(2,1),(9,0)]:
        near(exact(S('selftest',((0.,1.),(1.+gap,2.+gap)),.5,(12.5,),14.))[0],want)
    near(exact(S('equality',((0.,.5),),.5,(50.,),2.5))[0],1.)
    near(exact(S('below',((0.,.5),),.5,(49.99,),2.5))[0],0.)
    near(exact(S('no_input',(),.5,(99.,),2.5))[0],0.)
    near(exact(S('phase',((0.,7./6),),.5,(17.,),4.))[0],1/3)
    with out.open('w',newline='',encoding='utf8') as fp:
        w=csv.DictWriter(fp,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    print('45 / 45 exact vs independent 500 phases each, plus hand-checked threshold, re-entry and no-contact bounds.')
if __name__=='__main__':run(Path(sys.argv[1] if len(sys.argv)>1 else 'Threshold_Reentry.csv'))
