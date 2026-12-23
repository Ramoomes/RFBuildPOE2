"""Multi-charm shared Bijouborne energy and event-order sensitivities. No game cadence is assumed."""
from charge30 import Charm,solve,F
from itertools import permutations
from pathlib import Path
import csv

h=180
stone=Charm('Stone',20,40,F(3),'stun')
poison=Charm('Arakaali',20,40,F(3),'poison')
sanguis=Charm('Sanguis',30,40,F(3),'bleed',F(1,5),F(4))
beira=Charm('Beira',30,40,F(3),'ignite',F(0),F(4),kill_bonus=F(1,4))
ruby=Charm('Ruby',20,40,F(4),'fire_hit')
gold=Charm('Rite',80,80,F(1),'rare_kill')
dark=Charm('Amethyst',30,40,F(4),'chaos_hit')
layouts=[(stone,poison,sanguis),(stone,beira,ruby),(stone,ruby,gold),(poison,sanguis,dark),
         (stone,poison,sanguis,beira,ruby,gold)]
def schedule(case):
 if case=='NONE':return []
 if case=='MAP_LONG':
  return [(x,'kill',4 if x%12 else 10) for x in range(3,h,3)] + [(x,'rare_kill',0) for x in range(12,h,12)] + [(x,k,0) for n,k in enumerate(('stun','poison','bleed','ignite','fire_hit','chaos_hit'),1) for x in range(n,h,7+n)]
 if case=='BOSS_ISOLATED_STRESS':
  return [(x,k,0) for n,k in enumerate(('stun','poison','bleed','fire_hit','chaos_hit'),1) for x in range(n,h,9+n)]
 if case=='FIRE_BOUNDARY_PACK':
  return [(x,k,0) for x in range(2,h,8) for k in ('ignite','fire_hit')]
 if case=='FIRE_HIT_ONLY_PACK':
  return [(x,'fire_hit',0) for x in range(2,h,8)]
 if case=='ALTERNATING_APPLICATION':
  return [(x,'ignite' if x%2==0 else 'fire_hit',0) for x in range(2,h,7)]
 if case=='BEFORE_ONE_ADD':
  return [(130,'kill',80),(130,'rare_kill',0)]
 raise ValueError(case)
def track(layout,events,idx,g,d,r,energy_coeff,limit):
    results={c.name:solve(c,h,events,global_gain=g,global_duration=d,global_regen=r) for c in layout}
    raw=[]
    for c in layout:
        result=results[c.name]
        raw.extend((t,idx[c.name],c.name,int(result['cost'])) for t,_,_,_,state,_,_ in result['rows'] if state=='paid_use')
    energy=F(0); cast=[]; wasted=F(0); spent=0
    extended=[]
    for t,_,name,cost in sorted(raw):
        spent+=cost; energy+=energy_coeff*cost; proc=energy>=limit
        if proc:
            cast.append(t);wasted+=energy-limit;energy=F(0)
        extended.append((t,name,cost,float(energy),int(proc)))
    assert energy_coeff*spent==len(cast)*limit+wasted+energy
    assert all(r['conservation'] for r in results.values())
    return (cast,spent,wasted,extended)
out=Path(__file__).parent
evidence=[]; rows=[]
for layout in layouts:
 for case in ('NONE','MAP_LONG','BOSS_ISOLATED_STRESS','FIRE_BOUNDARY_PACK','FIRE_HIT_ONLY_PACK','ALTERNATING_APPLICATION','BEFORE_ONE_ADD'):
  schedule_ = schedule(case)
  for label,g,d,r,e in (('low-bijou',F(2,5),F(-1,2),F(0),F(26,10)),('best-bijou-vows-vale',F(9,10),F(-1,10),F(1,5),F(26,10)),('best-bijou-vows-vale-boundless-II',F(9,10),F(-1,10),F(1,5),F(7,2))):
   for limit in (50,70,90,160):
     orders=[layout,tuple(reversed(layout))]
     possible=[]
     for n,order in enumerate(orders):
      cast,spent,wasted,events=track(layout,schedule_,{c.name:j for j,c in enumerate(order)},g,d,r,e,limit)
      possible.append((len(cast),cast,spent,wasted,events))
      if len(layout)==3 and case in ('BOSS_ISOLATED_STRESS','FIRE_BOUNDARY_PACK','FIRE_HIT_ONLY_PACK','BEFORE_ONE_ADD') and n==0 and limit==70 and label=='best-bijou-vows-vale':
          evidence.extend([('+'.join(c.name for c in layout),case,t,name,cost,residual,proc)
                           for t,name,cost,residual,proc in events])
     first=[x[1][0] for x in possible if x[1]]
     rows.append(dict(layout='+'.join(c.name for c in layout),scenario=case,belt_profile=label,socket_threshold=limit,horizon=h,
                      paid_charges=possible[0][2],casts_min_of_two_orders=min(x[0] for x in possible),
                      casts_max_of_two_orders=max(x[0] for x in possible),first_cast_min=min(first,default=''),
                      first_cast_max=max(first,default=''),max_scenario_rate_per_min=max(x[0] for x in possible)*60/h))
     if case=='NONE':assert rows[-1]['casts_max_of_two_orders']==0
     if case=='BEFORE_ONE_ADD':assert rows[-1]['first_cast_min'] in (130,'')
with (out/'Multi_Charm_Triggers.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
with (out/'Multi_Charm_Event_Examples.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['layout','scenario','time_s','charm','paid','energy_after_event','cast']);w.writerows(evidence)
print(f'{len(rows)} multi charm profile cases + {len(evidence)} trace rows')
