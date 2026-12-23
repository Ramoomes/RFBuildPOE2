#!/usr/bin/env python3
"""Event-based conditional boss comparison; Radiance never summed with another Ignite."""
from dataclasses import dataclass
from bisect import bisect_right
from math import inf,isfinite

@dataclass(frozen=True)
class Rotation:
    windup:float
    cooldown:float  # time from action start to next action start, after all locks
    mana_cost:float
    hit:float       # independent direct damage per impact, already mitigated
    hits:int=1
    spacing:float=0.0

def actions(o, horizon, mana, regen, cost_scale=1.0, incoming_pause=0.0):
    vals=(o.windup,o.cooldown,o.mana_cost,o.hit,o.spacing,horizon,mana,regen,cost_scale,incoming_pause)
    if not all(isfinite(x) and x>=0 for x in vals) or o.cooldown<=0 or o.hits<1:
        raise ValueError('invalid rotation')
    cost=o.mana_cost*cost_scale
    if cost>mana: return
    t=0.;last=0.;have=mana
    while t+o.windup<=horizon:
        have=min(mana,have+(t-last)*regen)
        if have+1e-9<cost:
            if not regen: break
            t+=(cost-have)/regen
            have=min(mana,cost)
            if t+o.windup>horizon: break
        last=t;have=max(0.,have-cost)
        yield t
        t+=o.cooldown+incoming_pause

def impact_events(o, horizon, mana, regen, coverage=1, incoming_pause=0.0):
    if not 0<=coverage<=1: raise ValueError('coverage out of range')
    for launch in actions(o,horizon,mana,regen,incoming_pause=incoming_pause):
        for j in range(o.hits):
            t=launch+o.windup+j*o.spacing
            if t<=horizon: yield t,o.hit*coverage

def evaluate(hp,horizon,ignites,hits):
    """ignites (start,duration,dps) compete and only the strongest is active."""
    if not 0<hp<=inf or not 0<horizon<inf:raise ValueError('invalid target or horizon')
    knots={0.0,horizon};dmg={}
    ig=[]
    for start,dur,rate in ignites:
        if not all(isfinite(x) and x>=0 for x in (start,dur,rate)):raise ValueError('invalid Ignite')
        if dur>0 and start<horizon:
            end=min(horizon,start+dur);knots.update((start,end));ig.append((start,end,rate))
    for t,hit in hits:
        if not all(isfinite(x) and x>=0 for x in (t,hit)):raise ValueError('invalid hit')
        if t<=horizon:knots.add(t);dmg[t]=dmg.get(t,0)+hit
    ts=sorted(knots)
    total,rad,direct,ttk=0.,0.,0.,inf
    for j,t in enumerate(ts):
        if t in dmg:
            h=dmg[t];total+=h;direct+=h
            if total>=hp and ttk==inf:ttk=t
        if j==len(ts)-1:break
        active=max((r for a,b,r in ig if a<=t<b),default=0.)
        d=active*(ts[j+1]-t)
        if total<hp<=total+d and ttk==inf:ttk=t+(hp-total)/active
        total+=d;rad+=d
    return {'ttk_s':ttk,'damage_horizon':total,'ignite_damage_horizon':rad,'direct_damage_horizon':direct}
