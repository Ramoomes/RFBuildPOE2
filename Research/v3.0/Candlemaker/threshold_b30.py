"""Scenario model, NOT Path of Exile server timing.

The generic non-hit gate is 50 percentage points (GGG 0.3 official).
q and tau are scenario axes; the engine's clipped IgniteChanceOnHit is not q.
Exact uniform phase, one straight pass; optional checking a second encounter
after phase-independent gap with both retain and reset hypotheses. Track each
non-hit stack up to the documented 8s monster lifetime; do not add Ignites.
"""
from dataclasses import dataclass
from itertools import product
from math import ceil, sqrt
from pathlib import Path
import csv,json,sys

@dataclass(frozen=True)
class Profile:
 name:str
 dps:float
 dur:float
 radius:float
 scale_move:float
 proxy:float
 scope:str
 hold:bool=False

def steps(q, gate=.5):
 if q<=0:return float('inf')
 return max(1,ceil(gate/q-1e-12))

def boundaries(old_steps,m,gate=.5):
 """q interval for baseline exactly old_steps and boosted at most old_steps-1."""
 assert old_steps>=2 and m>0
 a,b=max(gate/old_steps,gate/(m*(old_steps-1))),gate/(old_steps-1)
 return (a,b) if a<b else None

def success(chip,tau,contact,ttl=8):
 n=steps(chip)
 if n==float('inf') or (n-1)*tau>=ttl:return 0
 return min(1,max(0,contact/tau-(n-1)))

def active_area(T,first,ttl):
 """Antiderivative in phase for clipped post-application damage."""
 h=max(0,T-first); return .5*h*h-.5*max(0,h-ttl)**2

def expected(q,tau,contact,horizon,rate,duration,targetHP,ttl=8):
 n=steps(q)
 if n==float('inf') or (n-1)*tau>=ttl:return (0,0,0,None)
 earliest=(n-1)*tau
 last=min(contact,n*tau)
 if last<=earliest:return (0,0,0,None)
 applied=(last-earliest)/tau
 # Non-hit stack cadence to start only. Damage after one Ignite remains after contact.
 capped_time=min(duration,targetHP/rate)
 damage=rate*(active_area(horizon,earliest,capped_time)-active_area(horizon,last,capped_time))/tau
 kill0=targetHP/rate
 killed=max(0,min(last,horizon-kill0)-earliest)/tau if kill0<=duration else 0
 return applied,damage,killed,(earliest+last)/2

def contact(r,x,absolute_v):
 return 2*sqrt(max(0,r*r-x*x))/absolute_v

def two_pass(q,tau,contact1,gap,contact2,reset,phase,ttl=8,gate=.5):
 """Earliest first Ignite; persistent vs contact-exit reset is a scenario switch."""
 allowed=((0,contact1),(contact1+gap,contact1+gap+contact2))
 end=allowed[-1][-1]; t=phase; stack=[]
 while t<end:
  if any(a<=t<b for a,b in allowed):
   if reset and t>=allowed[1][0]:stack=[s for s in stack if s>=allowed[1][0]]
   stack=[s for s in stack if t-s<ttl]
   stack.append(t)
   if q*len(stack)+1e-12>=gate:return t
  t+=tau
 return None

def estimate_proxy(v):
 # Lua pinned CalcOffence scales by pre-mitigation damage and *IGNITE chance multiplier*;
 # Radiance HitSpeed must be 0. Reconstruct proxy at zero crit, matching v2.9 methodology.
 # FireMin/Max here are recorded PoB output, separately from full skill ailment-source table.
 assert abs(v.get('hitSpeed',v['speed']))<1e-9
 if (v.get('minFire') is None or v.get('maxFire') is None):return None
 hi=(v['minFire']+v['maxFire'])/2
 # Those displayed FireMin/FireMax are post-mitigation here; inverse the recorded native factor.
 eff=v['fireEff']; assert eff>0
 hi/=eff
 return (hi/v['nativeEnemyThreshold']*v['igniteMultiplier']+v['baseFlam'])*(1+v['incFlam']/100)*v['moreFlam']

def save(p, rows):
 with p.open('w',newline='') as h:
  w=csv.DictWriter(h, list(rows[0]));w.writeheader();w.writerows(rows)

def main(log,out):
 o=Path(out); o.mkdir(parents=True,exist_ok=True)
 m=json.loads((Path(log).parent/'fixture_manifest.json').read_text())
 description={j[0]:j[1:] for j in m}
 alln={}
 for l in Path(log).read_text().splitlines():
  if not l.startswith('REOPEN24\t'):continue
  v=json.loads(l.split('\t',1)[1]);alln[v['id']]=v
 assert 'B3000_Control_Deep618' in alln
 table=[]
 for c,v in alln.items():
  desc,source=description[c]
  f=estimate_proxy(v)
  char=all(x>=y for x,y in zip(v['attributes'],v['required'])) and v['spirit']>=0 and v['points']<=123 and v['asc']<=8
  cap=v['resists']==[90,90,90,75]
  table.append(dict(id=c,description=desc,scope=source,char_gate=char,aldur_and_native_rune_gate=not v['illegal'],res_cap_deep=cap,
   objective_phys_12k=v['pools']['drained']['Physical']>=12000,protect_all=(char and not v['illegal'] and cap and v['pools']['drained']['Physical']>=12000 and v['ehp']>=55000 and v['regen']>=300 and v['radius']>=3.7),
   native_active=v['active'],native_proxy_pct=v['nativeFlammabilityProxy'],fire_preview_avg=v.get('avgFire'),unclipped_proxy_at_zero_cadence_pct=f,
   proxy_matches_clip=abs(min(100,f)-v['nativeFlammabilityProxy'])<.01 if f is not None else '',native_flam_inc=v['incFlam'],native_flam_mul=v['moreFlam'],
   light_model_dps=v['light'],light_model_ignite_s=v['duration'],one_full_ignite=v['light']*v['duration'],cRadius=v['radius'],
   ehp=v['ehp'],depleted_phys=v['pools']['drained']['Physical'],constant_regen=v['regen'],movement=v['move'],
   resists='/'.join(map(str,v['resists'])),attributes='/'.join(map(str,v['attributes'])),required='/'.join(map(str,v['required'])),points=v['points'],asc=v['asc'],native_reject=';'.join(v['illegal'])))
 save(o/'Protected_Candlemaker_Native.csv',table)
 tab={x['id']:x for x in table};counter_a=tab['B303_legacy'];counter_b=tab['B303_bare']
 p_ratio=counter_a['unclipped_proxy_at_zero_cadence_pct']/counter_b['unclipped_proxy_at_zero_cadence_pct']
 base=tab['B3000_Control_Deep618']; neutral=base['unclipped_proxy_at_zero_cadence_pct']
 models=[]
 # Named comparisons: matched pair + original-vs-tuned tradeoffs. Both Deep and
 # Candlemaker inherit unverified gear, so no unqualified result is in recommendations.
 chosen=['B3000_Control_Deep618','B3012_Current_Candlemaker_Puh_cap','B303_bare','B303_legacy','B303_legacy_inc','B302_plain_1ruby_fast','B302_plain_1ruby_long']
 for n in chosen:
  v=tab[n]
  models.append(Profile(n,v['light_model_dps'],v['light_model_ignite_s'],v['cRadius'],v['movement'],v['unclipped_proxy_at_zero_cadence_pct']/neutral,v['scope'],not v['char_gate'] or not v['aldur_and_native_rune_gate']))
 for n,v in tab.items():
  if 'B304' not in n:continue
  models.append(Profile(n,v['light_model_dps'],v['light_model_ignite_s'],v['cRadius'],v['movement'],v['unclipped_proxy_at_zero_cadence_pct']/neutral,v['scope'],not v['char_gate'] or not v['aldur_and_native_rune_gate']))
 grid=[]
 for v,tau,q,x,v0,hp,rho,mode in product(models,(.20,.40,.80,1.20),(.07,.09,.10,.11,.125,.15,.166,.18,.20,.23,.245,.25,.27,.34,.4,.5), (0,2,3.2), (5,8,11), (175000,1400000), (1,1.5), ('no_transfer','proxy_sensitivity')):
  if v.hold:continue
  factor=v.proxy if mode=='proxy_sensitivity' else 1
  qt=q*factor/rho
  c=contact(v.radius,x,v0*v.scale_move)
  a={'id':v.name,'scope':v.scope,'tau_assumed':tau,'q_baseline_assumed':q,'lateral_distance_m':x,'baseline_speed_mps_scenario':v0,
     'hp_scenario':hp,'threshold_multiplier_assumed':rho,'mapping_assumption':mode,'q_here_assumed':qt,'steps_if_long_enough':steps(qt),
     'traverse_window_s':c,'first_success_chance_scenario':success(qt,tau,c),'model_dps':v.dps,'one_full_ignite_raw':v.dps*v.dur}
  for t in (.5,1,2,3,5):
   pp, dmg,kill,tmin=expected(qt,tau,c,t,v.dps,v.dur,hp)
   a[f'dmg_from_entry_{t}']=dmg;a[f'dmg_from_success_{t}']=min(hp,min(v.dur,t)*v.dps)
   a[f'kill_prob_by_{t}']=kill
  a['first_success_delay_conditional_s']=tmin
  a['kill_by_exit_plus_1s']=expected(qt,tau,c,c+1,v.dps,v.dur,hp)[2]
  grid.append(a)
 save(o/'Threshold_Sensitivity_B30.csv',grid)
 intervals=[]
 for old,mul in product(range(2,6),(1.1,1.2,1.5,2,p_ratio)):
  l,r=boundaries(old,mul)
  intervals.append({'old_steps':old,'scale_assumed':mul,'lower_q_incl':l,'upper_q_excl':r,
   'saturation_q_incl':.5/mul})
 save(o/'Threshold_Intervals_B30.csv',intervals)
 rep=[]
 for q,tau,dwell,gap,reset in product((.09,.12,.167,.24,.34),(.4,.8,1.2),(.45,.9,1.6),(0,1,3,8), (False,True)):
  for k,s in [('control',1),('legacy_relative_proxy',p_ratio)]:
   hits=[two_pass(q*s,tau,dwell,gap,dwell,reset,tau*(j+.5)/512) for j in range(512)]
   t=[x for x in hits if x is not None]
   rep.append({'profile':k,'q_control_assumed':q,'tau_assumed':tau,'dwell_1_or_2':dwell,'gap_assumed':gap,
    'expiry_or_exit': 'reset_on_exit' if reset else 'expiry_only','relative_factor_assumed':s,
    'success_fraction_of_512_phases':len(t)/512,'success_conditional_mean_time':sum(t)/len(t) if t else '',
    'first_pass_fraction_exact':success(q*s,tau,dwell)})
 save(o/'Repeated_Pass_B30.csv',rep)
 print(json.dumps({'native_rows':len(table),'grid_rows':len(grid),'interval_rows':len(intervals),'second_pass_rows':len(rep),'matched_rel_proxy_factor':p_ratio}))
if __name__=='__main__':
 main(*sys.argv[1:])
