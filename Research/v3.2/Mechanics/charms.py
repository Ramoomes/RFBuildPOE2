"""Stress combinations on Stone Charm. Sources: PoB pinned Data/Bases/flask.lua & ModCharm.lua.
Inputs: observed v3.0 database 40 maximum charges, default cost 20, three-second duration at q0.
No in-game claim. Event tests count coverage BEFORE an event or triggering only after it.
"""
import csv,sys
from pathlib import Path
def run(times,cost,duration,rate):
    charges=40.;prev=0;until=-1;cover=triggers=misses=0;trace=[]
    for t in times:
        charges=min(40.,charges+(t-prev)*rate);prev=t
        if t<until:cover+=1;trace.append('covered')
        elif charges>=cost:
            charges-=cost;until=t+duration;triggers+=1;trace.append('trigger_only')
        else:misses+=1;trace.append('undercharged')
    return cover,triggers,misses,charges,trace
rows=[]
for affix,c,t,r in [('baseline',20,3,0),('duration30',20,3.9,0),('used30',14,3,0),('duration30_used30',14,3.9,0),('sylvan',20,3,.25),('duration30_sylvan',20,3.9,.25),('gained30_only',20,3,0),('duration30_sylvan_gained30_if_applies',20,3.9,.325)]:
 for label,ts in [('no_event',[]),('quick',[1,4.25,7.5,10.75]),('rare',[1,61,121]),('frequent',list(range(1,181,8))),('isolated',list(range(1,181,30)))]:
    cov,tr,miss,ch,seq=run(ts,c,t,r)
    assert cov+tr+miss==len(ts)
    rows.append(dict(loadout=affix,scenario=label,assumed_charges_per_second=r,cost=c,duration=t,n_events=len(ts),immune_before=cov,trigger_after_unprotected_event=tr,undercharged=miss,charges_after_last_event=ch,events=';'.join(seq)))
assert run([1,4.25,7.5,10.75],20,3,0)[:3]==(0,2,2)
assert run([1,4.25,7.5,10.75],20,3.9,0)[:3]==(2,2,0)
assert run([1,61,121],20,3,.25)[:3]==(0,3,0)
f=Path(sys.argv[1]);f.parent.mkdir(parents=True,exist_ok=True)
with f.open('w',newline='') as h:
 w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(len(rows),'PASS')

