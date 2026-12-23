#!/usr/bin/env python3
"""Reproducible assumed-event charm economy (no client inference)."""
from dataclasses import dataclass
from fractions import Fraction as F
from pathlib import Path
import csv, math, unittest, sys

@dataclass
class Charm:
    name: str; cost: int; cap: int; duration: F; kind: str
    regen: F = F(0); ground: F = F(0)
    local_used: F = F(0); local_duration: F = F(0)
    quality: F = F(0); local_gain: F = F(0)
    kill_bonus: F = F(0)

def solve(charm, horizon, events, *, global_used=F(0), global_duration=F(0), global_gain=F(0), global_regen=F(0), start=None,
          threshold=0, energy_multiplier=F(13,10), allow_refresh=False):
    # PoB-style duration precision is nearest 0.1 s. A different in-game
    # rounding/order is not established, so keep exact assumptions explicit.
    cost = math.floor(charm.cost*(1+charm.local_used+global_used))
    if not 1 <= cost <= charm.cap: raise ValueError(cost)
    duration = F(math.floor(charm.duration*(1+charm.local_duration+global_duration)*(1+charm.quality)*10+F(1,2)),10)
    if start is None: start = charm.cap
    if not 0 <= start <= charm.cap: raise ValueError(start)
    q = F(start); gross = F(0); paid=F(0); energy=F(0); offered_energy=F(0); lost_energy=F(0); stars=0; ignored_active=0
    last=F(0); current_end=F(-1); uses=[]; cast=[]; grounds=[]; rows=[]; lows=[]
    passive = (charm.regen+global_regen)*(1+global_gain+charm.local_gain)
    def add(value):
        nonlocal gross,q
        gross+=value; q=min(q+value,charm.cap)
    for t,kind,value in sorted(events,key=lambda x:x[0]):
        t=F(t)
        if not 0<=t<=horizon: raise ValueError(t)
        add((t-last)*passive); last=t
        before=q; new_cast=False; state=""
        if kind=="refill":
            add(charm.cap-q); state="full_refill"
        elif kind=="kill":
            add(F(value,2)*(1+global_gain+charm.local_gain+charm.kill_bonus)); state="kill_refill_only"
        elif kind=="bloom":
            add(F(value)); state="fixed_bloom_amount"
        elif kind in (charm.kind,"free_"+charm.kind):
            free=kind.startswith("free_")
            if t<current_end and not allow_refresh:
                ignored_active+=1; state="blocked_by_active_model"
            elif q<cost and not free:
                stars+=1; state="charge_starved"
            else:
                consumed = 0 if free else cost; q-=consumed; paid+=consumed
                uses.append((t,t+duration)); current_end=t+duration
                if charm.ground: grounds.append((t,t+charm.ground))
                state="free_use_stress" if free else "paid_use"
                if threshold:
                    e=2*energy_multiplier*consumed; offered_energy+=e; energy+=e
                    if energy>=threshold:
                        cast.append(t); lost_energy+=energy-threshold; energy=F(0); new_cast=True
        lows.append(q)
        rows.append([float(t),kind,float(before),float(q),state,float(energy),new_cast])
    add((horizon-last)*passive)
    def coverage(intervals):
        end=F(0); covered=F(0)
        for a,b in intervals:
            before=max(a,end); end=max(end,min(b,horizon)); covered+=max(F(0),min(b,horizon)-before)
        return covered
    return dict(cost=cost,duration=float(duration),start=start,used=len(uses),paid=float(paid),gained_gross=float(gross),
      first_use=float(uses[0][0]) if uses else "",last_use=float(uses[-1][0]) if uses else "",starved=stars,
      blocked_while_active=ignored_active,uptime=float(coverage(uses)/horizon),ground_placement_time=float(coverage(grounds)/horizon),
      casts=len(cast),first_cast=float(cast[0]) if cast else "",threshold=threshold,offered_energy=float(offered_energy),
      lost_energy=float(lost_energy),remaining_energy=float(energy),last_charges=float(q),lowest_charges=float(min(lows,default=F(start))),
      conservation=(paid<=start+gross and (not threshold or len(cast)*threshold+lost_energy+energy==offered_energy)),rows=rows)

class Test(unittest.TestCase):
    def test_cost_and_uptime(self):
        r=solve(Charm("Magic",20,40,F(3),"stun", local_used=F(-23,100)),60,[(0,"stun",0),(5,"stun",0),(10,"stun",0)])
        self.assertEqual((r["cost"],r["used"],r["starved"]),(15,2,1))
        self.assertAlmostEqual(r["uptime"],.1)
    def test_free_energy(self):
        r=solve(Charm("Stone",20,40,F(3),"stun"),60,[(0,"free_stun",0),(10,"stun",0),(20,"stun",0)],start=40,threshold=70)
        self.assertEqual((r["cast"] if "cast" in r else r["casts"],r["first_cast"],r["offered_energy"],r["lost_energy"]),(1,20,104,34))
        self.assertTrue(r["conservation"])
    def test_order_and_refill(self):
        c=Charm("Golden",80,80,F(1),"rare_kill")
        self.assertEqual(solve(c,60,[(1,"kill",30),(1,"rare_kill",0)],start=65)["used"],1)
        self.assertEqual(solve(c,60,[(1,"rare_kill",0),(1,"kill",30)],start=65)["used"],0)
    def test_ground_separate(self):
        r=solve(Charm("Beira",30,40,F(3),"ignite",ground=F(4)),10,[(1,"ignite",0)])
        self.assertEqual((r["uptime"],r["ground_placement_time"]),(.3,.4))
    def test_duration_branch(self):
        c=Charm("Magic",20,40,F(3),"stun",local_duration=F(25,100),quality=F(1,5))
        self.assertEqual(solve(c,10,[(0,"stun",0)],global_duration=F(3,10))["duration"],5.6)
    def test_no_adds(self):
        self.assertEqual(solve(Charm("Rite",80,80,F(1),"rare_kill"),60,[],threshold=70)["casts"],0)
    def test_rare_flurry(self):
        c=Charm("Stone",20,40,F(3),"stun")
        self.assertEqual(solve(c,10,[(0,"stun",0),(1,"stun",0)],allow_refresh=True)["used"],2)
        self.assertEqual(solve(c,10,[(0,"stun",0),(1,"stun",0)])["blocked_while_active"],1)

def main():
    C=Charm
    charms=[
      C("Stone white",20,40,F(3),"stun"),
      C("For Utopia",20,40,F(3),"stun"),
      C("For Utopia q20 sensitivity only",20,40,F(3),"stun",quality=F(1,5)),
      C("Magic Examiner Mixologist",20,40,F(3),"stun",local_used=F(-23,100),local_duration=F(3,10)),
      C("Magic Examiner Sylvan",20,40,F(3),"stun",regen=F(1,4),local_duration=F(3,10)),
      C("Magic Blooming Mixologist",20,40,F(3),"stun",local_used=F(-23,100)),
      C("Sanguis Heroum worst roll",30,40,F(3),"bleed",regen=F(15,100),ground=F(4)),
      C("Sanguis Heroum best roll",30,40,F(3),"bleed",regen=F(1,5),ground=F(4)),
      C("Arakaali's Gift",20,40,F(3),"poison"),
      C("Beira's Anguish",30,40,F(3),"ignite",ground=F(4),kill_bonus=F(1,4)),
      C("Rite of Passage",80,80,F(1),"rare_kill"),
    ]
    contexts=["first60_boss_pressure","three_min_boss_pressure","boss_no_eligible_events","start_empty_boss","slow_map_pressure","fast_map_pressure","eligibility_flood",
              "checkpoint_rare","free_use_pressure","ancient_bloom_stress"]
    tracks=[]
    for c in charms:
      for context in contexts:
        h=180 if context=="three_min_boss_pressure" else 60
        for vows,branch in [('None',{}),('Sun',dict(global_duration=F(3,10))),('Kabala',dict(global_gain=F(3,10))),
                            ('Kabala+Vale',dict(global_gain=F(3,10),global_regen=F(1,5)))]:
          for mode,threshold,equip,energy in [('No spell',0,{},F(13,10)),('Bijou .70 sec',70,{},F(13,10)),('Bijou .90 sec',90,{},F(13,10)),('Bijou low rolls .70',70,dict(global_gain=F(2,5),global_duration=F(-1,2)),F(13,10)),('Bijou best rolls .70',70,dict(global_gain=F(3,5),global_duration=F(-1,10)),F(13,10)),('Bijou best + Boundless I .70',70,dict(global_gain=F(3,5),global_duration=F(-1,10)),F(33,20)),('Bijou best + Boundless II .90',90,dict(global_gain=F(3,5),global_duration=F(-1,10)),F(7,4))]:
            if c.kind=="rare_kill" and context in {"first60_boss_pressure","three_min_boss_pressure","start_empty_boss","eligibility_flood","free_use_pressure","ancient_bloom_stress"}: continue
            if context=="first60_boss_pressure": events=[(j,c.kind,0) for j in range(1,h,10)]
            elif context=="three_min_boss_pressure": events=[(j,c.kind,0) for j in range(1,h,10)]
            elif context=="boss_no_eligible_events": events=[]
            elif context=="start_empty_boss": events=[(j,c.kind,0) for j in range(1,h,10)]
            elif context in {"slow_map_pressure","fast_map_pressure"}:
                step=6 if context=="slow_map_pressure" else 2
                events=[(j,"kill",2 if j%12 else 10) for j in range(step,h,step)]
                if c.kind=="rare_kill": events.extend((j,c.kind,0) for j in range(12,h,12))
                else: events.extend((j,c.kind,0) for j in range(1,h,6))
            elif context=="eligibility_flood": events=[(j,c.kind,0) for j in range(1,h,2)]
            elif context=="checkpoint_rare": events=[(5,"refill",0),(30,"refill",0),(50,"refill",0)]+[(j,c.kind,0) for j in (10,32,53)]
            elif context=="free_use_pressure": events=[(j,"free_"+c.kind,0) for j in range(1,h,4)]
            else: events=[(j,"bloom",5) for j in range(5,h,5)]+[(j,c.kind,0) for j in range(1,h,10)]
            r=solve(c,h,events,start=0 if context in {"start_empty_boss","checkpoint_rare"} else None,
                    threshold=threshold,energy_multiplier=energy,**{k:branch.get(k,0)+equip.get(k,0) for k in branch.keys()|equip.keys()})
            tracks.append(dict(charm=c.name,context=context,vows=vows,spell=mode,horizon=h,**{k:v for k,v in r.items() if k!="rows"}))
            assert r["conservation"]
    out=Path(__file__).parent/"Charge_Scenarios.csv"
    with out.open("w") as f:
        w=csv.DictWriter(f,fieldnames=list(tracks[0]));w.writeheader();w.writerows(tracks)
    print(f"{len(tracks)} deterministic scenarios -> {out.name}")

if __name__=="__main__":
    if "--test" in sys.argv: unittest.main(argv=[sys.argv[0]],verbosity=2)
    else: main()
