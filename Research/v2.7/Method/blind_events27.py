#!/usr/bin/env python3
"""Parametric event sensitivity; simulated outcomes, never claimed successful in the live game."""
import csv,random,math,sys,itertools,heapq
from pathlib import Path
states={'G000':((455683,5.5),(455683,5.5)),
        'short':((457898,5.5),(679105,3.708469055)),
        'long':((364991,8.618181818),(586198,5.366037736))}
def apply_events(ignite, windows, profile, end, expiry_gate):
 # Strength is determined at application time in this model, not continuously reapportioned.
 events=[(t,1,0) for t in ignite if t<=end]+[(l,0,1) for l,r in windows if l<=end]+[(r,0,-1) for l,r in windows if r<=end]+[(end,2,0)]
 active=[];now=0.;total=0.;blinded=0.;b=0;good=0;n=0
 for t,kind,v in sorted(events):
  while now<t:
   active=[(x,e) for x,e in active if e>now]
   nxt=min([t]+[e for x,e in active]);h=nxt-now;total+=h*max([0.]+[x for x,e in active]);blinded+=h*bool(b);now=nxt
  if kind==0:b+=v
  if kind==1:
   active=[(x,e) for x,e in active if e>t]
   if active and expiry_gate:continue
   rate,duration=profile[bool(b)];active.append((rate,t+duration));good+=bool(b);n+=1
 return [total/end,blinded/end,good,n]
def windows_causal(ignite,seed,end,rate,glare):
 r=random.Random(seed+10013);xs=[t+.05 for t in ignite];t=r.expovariate(rate) if rate else math.inf
 while t<end:xs.append(t);t+=r.expovariate(rate)
 ready=0;w=[]
 for t in sorted(xs):
  if t>=ready:
   ready=t+.726
   if r.random()<glare:w.append((t,t+4))
 return w
def causal_expiry(ignite, seed, end, ext, glare, profile):
 # A rejected while-burning pulse cannot generate a Fireflower event.
 rng=random.Random(seed+10013); e=[(t,1) for t in ignite]
 t=rng.expovariate(ext) if ext else math.inf
 while t<end:e.append((t,0));t+=rng.expovariate(ext)
 e.append((end,2));heapq.heapify(e);now=0.; expiry=0.; damage=0.; end_blind=0.; ready=0.; count=0; boosted=0; time_blind=0.; total=0.
 while e:
  t,kind=heapq.heappop(e)
  if t>end:break
  total+=damage*max(0.,min(expiry,t)-now)
  time_blind+=max(0.,min(end_blind,t)-now)
  now=t
  if kind==0 and t>=ready:
   ready=t+.726
   if rng.random()<glare:end_blind=t+4
  if kind==1 and t>=expiry:
   active=t<end_blind
   damage,duration=profile[active];expiry=t+duration;count+=1;boosted+=active
   if t+.05<end:heapq.heappush(e,(t+.05,0))
 return [total/end,time_blind/end,boosted,count]
def trial(kind,tau,p,contact,cycle,uptime,ext,glare,end,gate,N=512):
 results={k:[0.,0.,0.,0.] for k in states}
 for seed in range(N):
  r=random.Random(seed); t=r.random()*tau; phase=r.random()*cycle; ignite=[]
  while t<end:
   if r.random()<p and r.random()<contact:ignite.append(t)
   t+=tau
  if kind=='scheduled':
   w=[];phase-=cycle
   if uptime:
    while phase<end:
     t=phase+uptime*cycle
     if t>0:w.append((max(phase,0),t))
     phase+=cycle
  else:w=windows_causal(ignite,seed,end,ext,glare)
  for name,st in states.items():
   v=apply_events(ignite,w,st,end,gate);results[name]=[a+b for a,b in zip(results[name],v)]
 return {k:z for k,z in results.items()}
def main():
 if sys.argv[1:] == ['--test']:
  assert apply_events([0,0],[],((10,2),(20,1)),4,False)[0]==5
  assert apply_events([0],[(.2,2)],((10,2),(20,1)),4,False)[0]==5
  assert apply_events([0,1],[],((10,2),(20,1)),4,True)[3]==1
  assert abs(apply_events([0,3],[(1.5,4)],((10,2),(20,1)),4,False)[0]-10)<1e-9
  assert causal_expiry([0,1],0,4,0,1,((10,2),(20,1)))[3]==1
  print('5 event regression checks passed');return
 p=Path(sys.argv[1])
 dims=[]
 for (t,q,c),cy,u,e,g in itertools.product([(3,.85,1),(5,.8,1),(8,.65,1),(5,.8,.65)],[4,16],[0,.25,.5,.75,.9,1],[4,15,60],[False,True]):
  dims.append(('scheduled',t,q,c,cy,u,0.,0.,e,g))
 for t,x,j,e,g in itertools.product([3,5,8],[0.,.5,2.],[.5,1.],[4,60],[False,True]):
  dims.append(('reactive',t,.8,1,4,0.,x,j,e,g))
 with p.open('w',newline='') as o:
  w=csv.writer(o,lineterminator='\n'); w.writerow(['kind','pulse_s','success_proxy','contact_proxy','schedule_cycle_s','nominal_blind_uptime','external_arrival_rate','glare_hit_contact','window_s','no_refresh_until_expiry','profile','mean_damage_per_s','mean_time_blinded','proportion_applied_blinded','applications','seeds'])
  for a in dims:
   for k,(damage,blind,appl,n) in trial(*a).items(): w.writerow([*a,k,f'{damage/512:.5f}',f'{blind/512:.8f}',f'{appl/n:.8f}' if n else '',int(n),512])
 print(len(dims),'scenario rows, three profiles each; simulated')
if __name__=='__main__':main()
