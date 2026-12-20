#!/usr/bin/env python3
"""Build timed standalone spell comparisons from exact PoB rows, never CombinedDPS."""
import argparse,csv,itertools,json,math
from pathlib import Path
from boss_timing import Rotation,actions,impact_events,evaluate
p=argparse.ArgumentParser(description=__doc__)
p.add_argument('out',type=Path);p.add_argument('logs',nargs='+',type=Path)
a=p.parse_args()
results={}
for file in a.logs:
    for l in file.read_text().splitlines():
        if l.startswith('V29SPEED\t'):
            d=json.loads(l.split('\t',1)[1])
            results[d['id'],d['phase'],d['skill']]=d
def find(stem,skill,phase):
    a=[v for (i,p,s),v in results.items() if i.startswith(stem) and s==skill and p==phase and 'L15' in i]
    b=[v for (i,p,s),v in results.items() if i.startswith(stem) and s==skill and p==phase and 'L20' in i]
    return a+b
roles=[]
for ab in ('FB3','FB5','FB10'):
    for q in find('Boss__Flameblast','FlameblastPlayer',ab):
        o=q['stats'];stage=int(ab[2:])
        cast=max(.49,stage/o['CastRate']);wind=cast+.6
        assert o['ManaPerSecondCost']>0
        roles.append((q,Rotation(wind,wind,cast*o['ManaPerSecondCost'],o['AverageHit']),ab,'each stage, plus .6s release'))
for q in find('Boss__Firestorm','FirestormPlayer','walk'):
    o=q['stats']
    # Source: 5 uninfused impacts/s; model first impact after 0.2s and replace no earlier than duration.
    wind=1/o['CastRate']
    duration=o.get('Duration',o.get('SkillDuration'))
    assert duration and duration>0
    roles.append((q,Rotation(wind+.2,max(wind,duration),o['ManaCost'],o['AverageHit'],
            max(1,math.floor((duration+1e-8)/.2)),.2),'Storm','five impacts/s uninfused; no max-overlap claim'))
for q in find('Boss__EmberFusillade','EmberFusilladePlayer','walk'):
    o=q['stats'];num=3
    delay=o.get('Duration',o.get('SkillDuration'))
    assert delay and delay>0 and o['CastRate']>0
    # One group of 3 manual casts before hover resets; wait for release before retry.
    wind=num/o['CastRate']+delay + 0.1
    roles.append((q,Rotation(wind,wind+.2,o['ManaCost']*num,o['AverageHit'],num,.1),'Ember3',
            'three casts; last-cast hover; assumed 0.1s projectile travel'))
assert len(roles)>=10,len(roles)
rows=[]
for q,o,tag,note in roles:
    s=q['stats']
    assert s['Str']>=s['ReqStr'] and s['Dex']>=s['ReqDex'] and s['Int']>=s['ReqInt'],q['id']
    r=results[q['id'],'walk','RadiancePlayer']
    # Exogenous Radiance contact schedules, independent of addon; no assumed spell increase to Radiance apply rate.
    for horizon,hp,delay,period,coverage,pause in itertools.product((8.,20.),(1_600_000,4_500_000,8_000_000),
            (.6,1.5,3.), (2.5,5.), (.25,1.), (0.,.8)):
        starts=[delay+i*period for i in range(20) if delay+i*period<horizon]
        ign=[(x,r['duration'],r['light']) for x in starts]
        hits=list(impact_events(o,horizon,s['ManaUnreserved'],s['ManaRegen'],coverage,pause))
        base=evaluate(hp,horizon,ign,[]);test=evaluate(hp,horizon,ign,hits)
        ttk=lambda d:'' if not math.isfinite(d['ttk_s']) else d['ttk_s']
        rows.append(dict(id=q['id'],rotation=tag,note=note,native_hit=o.hit,depleted_phys=q['depleted']['Physical'],
            n_queued_cast_patterns=len(list(actions(o,horizon,s['ManaUnreserved'],s['ManaRegen'],incoming_pause=pause))),
            mana_cost_cycle=o.mana_cost,mana_regen=s['ManaRegen'],contact_delay_hyp=delay,reignite_period_hyp=period,
            coverage_hyp=coverage,pause_s=pause,hyp_target_hp=hp,horizon_s=horizon,base_TTK=ttk(base),hybrid_TTK=ttk(test),
            baseline_damage=base['damage_horizon'],hybrid_damage=test['damage_horizon'],
            no_ignite_addon_damage=test['direct_damage_horizon'],created_hits_due_horizon=len(hits)))
with a.out.open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(len(roles),'legal native rotations,',len(rows),'paired target/cadence/coverage scenarios')
