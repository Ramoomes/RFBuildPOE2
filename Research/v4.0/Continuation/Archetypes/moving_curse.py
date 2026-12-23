"""Synthetic area effectively cleared per second of a single straight uninterrupted pass.
Only first successful Radiance Ignite credited. Not a map time, no character actions.
Labels/speed/HP/period/success are assumptions, not in-client measurements.
"""
import argparse,csv,json,math
from pathlib import Path
from functools import lru_cache

def prob(t,T,k,p):
    """Uniform first eligible phase; first success amongst Bernoulli trials before t."""
    z=max(0.,t/T-(k-1)); n=math.floor(z); f=z-n
    return 1.-(1-p)**n*(1.-p*f)

def single(y,v,R,C,a,b,d,H,T,k,p):
    """Stationary target, curse radius C>=R; time zero starts at entry into R.
    b is damage rate inside C; a outside C. All curse radii concentric.
    Returns P(kill eventually) for dynamic target debuff and frozen-at-application upper
    bound, plus P(kill before leaving Radiance), P(first successful application)."""
    assert C>=R>0 and v>0 and b>=a>0 and d>0 and H>0 and k>=1 and T>0 and 0<=p<=1
    if abs(y)>=R: return (0.,)*4
    x=math.sqrt(R**2-y*y); rr=2*x/v; cc=(x+math.sqrt(C**2-y*y))/v
    L=d*a; U=d*b
    apply=prob(rr,T,k,p)
    if H>U: return 0.,0.,0.,apply
    # A dynamic first ignite kills if enough of its lifetime is spent inside aura.
    latest=rr if H<=L else min(rr,cc-(H-L)/(b-a))
    dyn=prob(latest,T,k,p); by_exit=prob(rr-H/b,T,k,p)
    return dyn,apply,by_exit,apply

def inputs(repo):
    source=repo/'Research'
    data={r['id']:r for r in csv.DictReader((source/'v3.2/Architectures/native_trials.csv').open())}
    keep=['MP_S_M7','MP_F_M7','MPR_0','MPR_2','MPR_4','MPR_6','MP_L_M7']
    d={n:(float(data[n]['radius']),float(data[n]['radius']),float(data[n]['model_applied']),float(data[n]['model_applied']),float(data[n]['duration'])) for n in keep}
    envelopes=json.loads((source/'v4.0/Spirit/Curse_Envelope.json').read_text())
    for n in sorted({r['id'] for r in envelopes if r['id'].startswith('V4_Auto_')}):
        vals={r['penalty']:r for r in envelopes if r['id']==n}
        d[n]=(d['MP_F_M7'][0],vals[0]['curse_radius'],vals[-100]['model'],vals[0]['model'],d['MP_F_M7'][-1])
    return d

def calc(params,H,v,T,k,p,N):
    R,*_=params
    sums=[0.]*4
    for i in range(N):
        y=(i+.5)*R/N
        for j,h in enumerate(single(y,v,*params,H,T,k,p)): sums[j]+=h
    return [2*R*v*s/N for s in sums]

def selftest():
    e=1e-11
    # At v=1 enter unit radius for 2 s. Identical rate and single pulse uniformly 0..1.
    assert all(abs(x-y)<e for x,y in zip(single(0,1,1,1,2,2,2,2,1,1,1),[1,1,1,1]))
    assert single(1,1,1,1,2,3,2,2,1,1,1)==(0.,)*4
    assert single(0,10,1,1,2,3,2,1,1,2,1)==(0.,)*4
    # R=1,C=2,v=2: window R=1, C exit 1.5; need 1.25 s at bonus.
    got=single(0,2,1,2,4,8,2,13,1,1,1)
    assert all(abs(x-y)<e for x,y in zip(got,[.25,1.,0.,1.]))
    # Direct phase/first-success sum, independent piecewise integration crosscheck.
    max_err=0
    for H in (10,70,130,185):
        for v in (2,5):
            for k in (1,2):
                a,b,d,T,p,R,C,y=60.,100.,2.,.6,.72,3.7,4.2,.64
                n=1800; su=[0.]*4
                xr=math.sqrt(R**2-y**2); end=2*xr/v; c=(xr+math.sqrt(C**2-y**2))/v
                for i in range(n):
                    t=(i+.5)*T/n+(k-1)*T; w=p
                    while t<end:
                        dmg=b*min(d,max(0,c-t))+a*max(0,d-max(0,c-t))
                        for z,ok in enumerate((dmg>=H,b*d>=H,b*min(d,end-t)>=H,True)):
                            su[z]+=w/n if ok else 0.
                        t+=T; w*=1-p
                ex=single(y,v,R,C,a,b,d,H,T,k,p)
                max_err=max(max_err,*[abs(x-z) for x,z in zip(ex,su)])
    assert max_err<=.001, max_err
    for v in (1.,4.,8.):
        C=calc((3.,3.,1.,1.,12.),1.,v,.00001,1,1,512)
        assert abs(C[0]-6*v)<e
    return max_err

def main():
    arg=argparse.ArgumentParser();arg.add_argument('repo',type=Path);arg.add_argument('out',type=Path); ns=arg.parse_args()
    err=selftest(); pro=inputs(ns.repo); rows=[]; diff=0.
    for Hp in (100000,750000,1250000,1400000,1500000,1600000,1750000):
      for name,pars in pro.items():
       for v in (4.,6.,8.):
        for T,k,p,label in ((.5,1,1.,'fast_eligible'),(.5,3,.65,'delayed_eligible'),(.5,3,1.,'post_gate_guaranteed'),(.75,2,.8,'mid_eligible')):
         vals=calc(pars,Hp,v,T,k,p,2048); low=calc(pars,Hp,v,T,k,p,1024)
         diff=max(diff,*[abs(x-z) for x,z in zip(vals,low)])
         rows.append(dict(profile=name,target_hp_hyp=Hp,walk_m_s_hyp=v,scenario=label,period_s_hyp=T,first_eligible_pulse_hyp=k,p_hyp=p,
          radius_m=pars[0],aura_radius_m_if_present=pars[1] if pars[2]!=pars[3] else '',model_outside=pars[2],model_inside=pars[3],ignite_s=pars[4],
          kill_lane_dynamic_m2_s=vals[0],kill_lane_frozen_upper_m2_s=vals[1],kill_before_exit_m2_s=vals[2],application_lane_m2_s=vals[3]))
    with (ns.out/'moving_curse.csv').open('w',newline='') as f:
        wr=csv.DictWriter(f,fieldnames=rows[0]);wr.writeheader();wr.writerows(rows)
    result={'cases':len(rows),'profiles':len(pro),'max_quadrature_difference_1024_2048_m2_s':diff,'max_independent_phase_check_prob_error':err,'game_client':False,
            'geometry':'concentric circular auras on a straight pass through uniform stationary targets; no second hit, spread, obstacles, pack density or immunity',
            'units':'m2/s of target locations eligible to die across walking time (not kills/s or maps/hour); actual kills and time unknown'}
    (ns.out/'moving_curse_qa.json').write_text(json.dumps(result,indent=2)+'\n')
    print(result)
if __name__=='__main__':main()
