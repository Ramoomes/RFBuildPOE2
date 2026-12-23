"""Isolate interaction under a controlled scenario: same exact native profile,
same geometry, same seed; switch spread and death hit branches. Not a game result."""
import csv,itertools,statistics
from chain_scenario import read,sim,OUT
a=read(OUT/'stable.log'); b=read(OUT/'dev.log');assert a==b
rep=[]
for l in (65,75):
 base=a[f'L{l:03}_BASE']
 for id in (f'L{l:03}_FD_long',f'L{l:03}_FD_wide'):
  r=a[id]
  for spacing,rare,hpsec,delay,speed,mode in itertools.product((1.2,2.4),(False,True),(0.5,1.,3.),(.25,.75,1.5),(3.,5.),('conservative','fresh')):
   coords=[(i*spacing,j*spacing) for i in range(5) for j in (-2,-1,0,1,2)]
   hp=[base['model']*hpsec*(5 if rare and i==12 else 1) for i in range(25)]
   v={}
   for spr,death in itertools.product((False,True),repeat=2):
    q=.6 if death else 0
    rr=[sim(r,hp,coords,speed,delay,k,mode,q=q,spread=spr) for k in range(24 if death else 1)]
    v[spr,death]={k:statistics.mean(x[k] for x in rr) for k in ('dead_exit','dead_exit_6','explosion_kills')}
   dif=lambda key:v[True,True][key]-v[False,True][key]-v[True,False][key]+v[False,False][key]
   rep.append(dict(id=id,spacing=spacing,rare5x=rare,hpsec=hpsec,delay=delay,speed=speed,propagation=mode,none=v[0,0]['dead_exit'],spread_only=v[1,0]['dead_exit'],explosion_only=v[0,1]['dead_exit'],both=v[1,1]['dead_exit'],interaction_exit=dif('dead_exit'),interaction_final=dif('dead_exit_6'),none_final=v[0,0]['dead_exit_6'],spread_final=v[1,0]['dead_exit_6'],explosion_final=v[0,1]['dead_exit_6'],both_final=v[1,1]['dead_exit_6']))
with (OUT/'Factorial.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rep[0]);w.writeheader();w.writerows(rep)
assert all(r['interaction_exit']==0 for r in rep if r['spacing']==2.4)
for x in sorted(rep,key=lambda x:x['interaction_exit'],reverse=True)[:5]:print(x)
print('factorial rows',len(rep),'positive conditional interaction at exit',sum(x['interaction_exit']>1e-9 for x in rep),'negative',sum(x['interaction_exit']< -1e-9 for x in rep))
