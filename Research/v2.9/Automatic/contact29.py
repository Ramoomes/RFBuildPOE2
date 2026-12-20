#!/usr/bin/env python3
"""Analytic check independent from sequence simulator. No fitted encounter constants."""
import csv,math,json,sys
from pathlib import Path
METERS_PER_SECOND_BASE_CONTROL=5.5/1.269
def contact(r,b,v):
 if not all(map(math.isfinite,(r,b,v))) or r<0 or v<=0:raise ValueError('invalid geometry')
 return 2*math.sqrt(max(0.0,r*r-b*b))/v
def prob(window,tick,chip):
 if tick<=0 or chip<=0:raise ValueError('invalid pulse assumptions')
 n=math.ceil(.5/chip-1e-12)
 return min(1.,max(0.,window/tick-(n-1)))
def attack(r,b,v,tick,chip,power,duration,hp,linger=0.):
 dwell=contact(r,b,v)
 if power<=0 or duration<=0 or hp<=0 or linger<0:raise ValueError('invalid damage or timing')
 if abs(b)>=r:return (dwell,0.,0.,0.)
 hit=prob(dwell,tick,chip)
 first=hit*tick/2 + (math.ceil(.5/chip-1e-12)-1)*tick if hit else None
 kill=prob(min(dwell,dwell+linger-hp/power),tick,chip) if hp<=power*duration else 0.
 return (dwell,hit,kill,first)
def rows(*p):
 for fn in p:
  for ln in Path(fn).read_text().splitlines():
   if ln.startswith('V29SPEED\t'):yield json.loads(ln.split('\t',1)[1])
def main():
 af=[];cs={}
 for r in rows(*sys.argv[1:]):
  if r['skill']!='RadiancePlayer' or not r.get('light',0) or r['phase'] not in ('walk','sprint'):continue
  cs[r['id'],r['phase']]=r
 for (id,phase),r in cs.items():
  p=r['light'];d=r['duration'];rad=r['radius'];v=METERS_PER_SECOND_BASE_CONTROL*r['stats']['EffectiveMovementSpeedMod']
  for tick,chip in [(0.6,.2),(.6,.35),(.6,.5),(1.,.2),(1.,.35),(1.,.5)]:
   for offset in (0.,2.0,3.2,4.1,4.9):
    for hp in (175000,350000):
     for linger in (0.,1.):
      dw,h,k,f=attack(rad,offset,v,tick,chip,p,d,hp,linger)
      af.append([id,phase,rad,r['stats']['EffectiveMovementSpeedMod'],v,offset,tick,chip,hp,linger,p,d,dw,h,k,f])
 cw=csv.writer(sys.stdout);cw.writerow('case phase radius_m native_move base_scenario_speed_mps geo_offset_m tick_s hypothetical_flammability_per_tick hypothetical_target_hp post_exit_s active_model duration_s contact_s any_ignite_probability unconditional_kill_probability mean_first_ignite_given_success_s'.split());cw.writerows(af)
if __name__=='__main__':main()
