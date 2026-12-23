"""Scenario only: event-driven one-pass pack geometry, no claimed game pulse/health.
Input native MODEL active and actual conditional explosion hit from PoB; no owner data.
Each enemy can receive ONE successful Ignite; no competing Ignite sums/refresh.
Propagation eligibility of propagated effects and inherited duration intentionally bracketed.
Death explosion does not itself Ignite; no invented effect before death.
"""
import json,math,heapq,random,csv,statistics,itertools
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'Chain'
def read(p):return {r['id']:r for ln in p.read_text().splitlines() if ln.startswith('V44_CHAIN ') for r in [json.loads(ln[10:])]}
def sim(profile, hp, coords, speed, delay, seed, mode, q=.6,resist_factor=1, spread=True, start=None):
    # exact event ordering: expiry/death before simultaneous spread; spatially static scenario
    d=profile['model']; dur=profile['duration'];rad=profile['radius']; er=profile['explosion'][0]['rad'] if profile['explosion'] else 0
    # 1000 & 10000 controls demonstrate near-linear scaling; use larger sample to reduce rounding.
    hit_fraction=profile['explosion'][-1]['hit']/profile['explosion'][-1]['corpseLife'] if er else 0
    start=min(x for x,y in coords)-4.0 if start is None else start
    maxexit=(max(x for x,y in coords)+4.0-start)/speed
    n=len(coords);life=list(hp);ign=[None]*n;expiry=[0.]*n;dead=[None]*n;source=['']*n
    dist=[[math.dist(x,y) for y in coords] for x in coords]; events=[];order=0
    def push(t,kind,i,j=-1):
        nonlocal order
        order+=1;heapq.heappush(events,(t,kind,order,i,j))
    for i,(x,y) in enumerate(coords):
        if abs(y)>rad:continue
        half=math.sqrt(max(0,rad*rad-y*y));entry=max(0,(x-half-start)/speed);exit=(x+half-start)/speed
        if entry+delay<=exit+1e-10:push(entry+delay,3,i)
    rng=random.Random(seed);eligible=[rng.random()<q for _ in coords] # coupled across profile variants
    t0=0.;first_ignite=None;first_death=None;deaths=[];checks=[.25,.5,1,2,3,5,maxexit,maxexit+dur,maxexit+6];samples={}
    for tt in checks:push(tt,4,-1)
    counts={'direct':0,'spread':0,'explosions':0,'explosion_kills':0}
    def ignite(t,i,origin,exp):
        nonlocal first_ignite
        if dead[i] is not None or ign[i] is not None or exp <=t:return
        ign[i]=t;expiry[i]=exp;source[i]=origin;counts[origin]+=1
        if first_ignite is None:first_ignite=t
        push(exp,1,i)
        if spread and (origin=='direct' or mode!='conservative'):
            push(t+.5,2,i)
    def kill(t,i,via):
        nonlocal first_death
        if dead[i] is not None:return
        dead[i]=t;life[i]=0;deaths.append(t)
        if first_death is None:first_death=t
        if via=='explosion':counts['explosion_kills']+=1
        if er and eligible[i] and ign[i] is not None and t<=expiry[i]+1e-9 and (source[i]=='direct' or mode!='conservative'):
            # Evidence only for direct Radiance-attributed Ignite; other attribution bracketed.
            counts['explosions']+=1
            for j in range(n):
                if j!=i and dead[j] is None and dist[i][j]<=er:
                    life[j]-=hp[i]*hit_fraction*resist_factor
                    if life[j]<=1e-9:kill(t,j,'explosion')
    while events:
        nextt,kind,_,i,j=heapq.heappop(events)
        # integrate active burns until earliest death or next discrete event
        while t0<nextt-1e-10:
            burning=[k for k in range(n) if dead[k] is None and ign[k] is not None and expiry[k]>t0+1e-10]
            dt=min([nextt-t0]+[life[k]/d for k in burning])
            for k in burning:life[k]-=d*dt
            t0+=dt
            new=[k for k in burning if dead[k] is None and life[k]<=1e-7]
            for k in new:kill(t0,k,'ignite')
            if dt<1e-12 and not new:raise RuntimeError('event stalled')
        t0=nextt
        if kind==3:ignite(t0,i,'direct',t0+dur)
        elif kind==2:
            if dead[i] is None and expiry[i]>t0:
                for k in range(n):
                    if k!=i and dist[i][k]<=1.5+1e-9:
                        end=t0+dur if mode=='fresh' else expiry[i]
                        ignite(t0,k,'spread',end)
        elif kind==4:samples[nextt]=sum(x is not None for x in dead)
    return dict(first_ignite=first_ignite,first_death=first_death,n=n,dead_final=sum(x is not None for x in dead),exit=maxexit,dead_exit=samples[maxexit],dead_exit_6=samples[maxexit+6],**{f'dead_{t:g}s':samples[t] for t in [.25,.5,1,2,3,5]},**counts)
def main():
    a=read(OUT/'stable.log');b=read(OUT/'dev.log');assert a==b
    # No actual enemy HP assumed; normalized to baseline active damage during k hypothetical seconds.
    rows=[]
    for lvl in (45,55,65,75,90):
       profiles=[r for r in a.values() if r['level']==lvl];base=a[f'L{lvl:03}_BASE']
       for shape, spacing, hpsec, latency, speed, mode in itertools.product(('solo','line','dense'),(1.2,2.4),(.25,1.,3.,5.),(.25,.75,1.5),(3.,5.),('conservative','fresh')):
        if shape=='solo' and spacing==2.4:continue
        coords=[(0,0)] if shape=='solo' else ([(i*spacing,0) for i in range(5)] if shape=='line' else [(i*spacing,j*spacing) for i in range(5) for j in (-2,-1,0,1,2)])
        hp=[base['model']*hpsec for _ in coords]
        for r in profiles:
         runs=[sim(r,hp,coords,speed,latency,s,mode) for s in range(12 if r['explosion'] else 1)]
         rows.append({'id':r['id'],'shape':shape,'spacing_m':spacing,'hypothetical_hp_in_base_dps_seconds':hpsec,'assumed_first_delay_s':latency,'assumed_speed_m_s':speed,'spread_model':mode,'seeds':len(runs),'n':len(coords),'first_ignite_s':runs[0]['first_ignite'],'first_death_s':runs[0]['first_death'],**{k:statistics.mean(x[k] for x in runs) for k in ('dead_final','dead_exit','dead_exit_6','dead_0.25s','dead_0.5s','dead_1s','dead_2s','dead_3s','dead_5s','direct','spread','explosions','explosion_kills')}})
    with (OUT/'Pack_scenarios.csv').open('w',newline='') as f:
     w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    # grouped sensitivity; no weighting as real prevalence
    ref={(r['id'],*tuple(r[k] for k in ('shape','spacing_m','hypothetical_hp_in_base_dps_seconds','assumed_first_delay_s','assumed_speed_m_s','spread_model'))):r for r in rows}
    cmp=[]
    for r in rows:
      if r['id'].endswith('BASE'):continue
      baseref=ref[(r['id'][:4]+'_BASE',*tuple(r[k] for k in ('shape','spacing_m','hypothetical_hp_in_base_dps_seconds','assumed_first_delay_s','assumed_speed_m_s','spread_model')))]
      cmp.append(dict(r,delta_exit=r['dead_exit']-baseref['dead_exit'],delta_final=r['dead_exit_6']-baseref['dead_exit_6']))
    with (OUT/'Pack_delta.csv').open('w',newline='') as f:
     w=csv.DictWriter(f,fieldnames=cmp[0]);w.writeheader();w.writerows(cmp)
    print('scenarios',len(rows),'pairs',len(cmp))
    # test invariants and direct controls
    p=a['L065_BASE'];f=a['L065_FD_long']
    z=sim(p,[p['model']*.25],[(0,0)],3,.25,0,'conservative');assert z['dead_exit_6']==1 and z['explosions']==0
    z=sim(f,[p['model']*3],[(0,0)],3,.25,0,'conservative');assert z['dead_exit_6']==0 and z['explosions']==0
    z=sim(f,[p['model']*.25,p['model']*3],[(0,0),(0,1.2)],3,.25,1,'fresh',q=0);assert z['explosions']==0
    assert all(0<=r['dead_exit_6']<=r['n'] and r['direct']+r['spread']<=r['n'] for r in rows)
    for lvl in (45,55,65,75,90):
     for id in sorted(x for x in a if x.startswith(f'L{lvl:03}') and not x.endswith('BASE')):
      for mode in ('conservative','fresh'):
       q=[r for r in cmp if r['id']==id and r['spread_model']==mode]
       print(id,mode, len(q), 'final improves',sum(r['delta_final']>1e-9 for r in q),'worsens',sum(r['delta_final']< -1e-9 for r in q),'mean',round(statistics.mean(r['delta_final'] for r in q),3))
if __name__=='__main__':main()
