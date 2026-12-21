"""Deterministic solo-boss life-flow stress model. Inputs are post-mitigation Life damage."""
from dataclasses import dataclass
import argparse, csv, itertools
from pathlib import Path

@dataclass(frozen=True)
class Build:
    id: str
    maxlife: float
    regen: float
    ward: float=0
    ton: float=301
    ton_interval: float=8.7

@dataclass(frozen=True)
class Scenario:
    id: str
    horizon: int
    degen: float
    hit: float
    hit_period: int
    first_hit: int=1
    big: float=0
    big_period: int=0

BUILDS=(
 Build('Deep_618K',3728,329.1),
 Build('Deep_414_Regen',3738,414),
 Build('Masterwork_Recovery_Paid8',4506,663.7),
)
SCENARIOS=(
 Scenario('steady',180,375,0,1),
 Scenario('spike_walk',180,270,1050,6),
 Scenario('spike_tax',180,380,1100,6),
 Scenario('extra_spike',180,240,600,4,1,1650,13),
 Scenario('lethal_hit',180,0,0,1,1,4000,13),
)

def run(b,s,phase=1,ton=True,manual_flask_uses=0,flask_max=700,flask_threshold=.35,ward=False):
    """Overlapping hit before same-time recovery, no kills/refills/assumed charm uptime.
    Ward only added as selectable fresh-buffer sensitivity, once per fatal crossing with explicit 5%/s recharge.
    Continuous degen may itself cross 0; no model converts its loss into flask recovery.
    Manual flask is an instantaneous upper-bound substitute for actual timed recovery.
    """
    assert 0<=phase<=1 and b.maxlife>0 and b.regen>=0 and b.ton_interval>0 and s.hit_period>0
    assert s.horizon>0 and min(s.hit,s.degen,s.big,s.big_period)>=0
    assert manual_flask_uses>=0 and flask_max>=0 and 0<=flask_threshold<=1
    events={}
    def add(t,k,a):
        if t<=s.horizon: events.setdefault(round(t,8),[]).append((k,a))
    for t in range(s.first_hit,s.horizon+1,s.hit_period):
        if s.hit: add(t,0,s.hit)
    if s.big_period:
        for t in range(s.big_period,s.horizon+1,s.big_period): add(t,0,s.big)
    if ton:
        n=0
        while (n+phase)*b.ton_interval<=s.horizon:
            add((n+phase)*b.ton_interval,1,b.ton)
            n+=1
    add(s.horizon,2,0)
    cur=b.maxlife; wall=0.; minlife=cur; deatht=None
    reg=u_ton=u_flask=u_ward=0.; used=tick=0
    available=b.ward if ward else 0.
    # This protocol deliberately excludes Ward from degen; models Ward ONLY on the declared HIT events.
    for t,events_here in sorted(events.items()):
        dt=t-wall
        net=b.regen-s.degen
        if ward:
            available=min(b.ward,available+dt*b.ward*.05)
        if net<0 and cur+net*dt<=0:
            active=cur/-net
            reg+=active*b.regen; deatht=wall+active; cur=minlife=0.; break
        cur2=min(b.maxlife,cur+dt*net)
        reg+=min(dt*b.regen,max(0.,b.maxlife+dt*s.degen-cur))
        cur=cur2; wall=t; minlife=min(minlife,cur)
        for kind,a in sorted(events_here):
            if kind==0:
                cur-=a
                if cur<=0 and ward and available>=1-cur:
                    need=1-cur; available-=need; u_ward+=need; cur=1.
                if cur<=0:
                    deatht=t; cur=minlife=0.; break
                minlife=min(minlife,cur)
            elif kind==1:
                d=min(a,b.maxlife-cur); cur+=d; u_ton+=d; tick+=1
        if deatht is not None: break
        if cur/b.maxlife<=flask_threshold and used<manual_flask_uses and t<s.horizon:
            used+=1; d=min(b.maxlife-cur,flask_max); cur+=d; u_flask+=d
    return {'alive': deatht is None,'death_s': '' if deatht is None else round(deatht,4),
            'end_life':round(cur,4),'min_life':round(minlife,4),
            'regen_effective_HP':round(reg,4),'ton_effective_HP':round(u_ton,4),
            'ton_uses':tick,'flask_effective_HP':round(u_flask,4),'flask_uses':used,
            'ward_absorbed':round(u_ward,4),'cannibalism_HP':0}

def write(path):
    rows=[]
    for b,s,phase,ton,flask in itertools.product(BUILDS,SCENARIOS,(0,.25,.50,.75,1),(False,True),(0,2)):
        rows.append({'build':b.id,'life':b.maxlife,'regen_HP_s':b.regen,'scenario':s.id,
            'incoming_degen_HP_s':s.degen,'hit_after_mitigation_each':s.hit,'hit_every_s':s.hit_period,
            'big_hit_after_mitigation':s.big,'big_every_s':s.big_period,'phase_fraction':phase,
            'ton_enabled':ton,'manual_flask_budget_upper_bound':flask,'horizon_s':s.horizon,
            **run(b,s,phase=phase,ton=ton,manual_flask_uses=flask)})
    with path.open('w', encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('output',type=Path);write(p.parse_args().output)
