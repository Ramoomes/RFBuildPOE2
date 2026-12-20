#!/usr/bin/env python3
"""Scenario comparison from a canonical finalist CSV (no measured-client rows)."""
import argparse,csv,math
from contact_kernel import pass_total,cdf,expiry_gated,test
Q=(.25,.5,.75,1,1.25,1.5,2,2.5,3,4,5,6,7,8)
def run(src,dest):
 with open(src,encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
 out=[]
 for r in rows:
  for layer,a,rr in [('native',r['native_dev'],r['native_radius']),('Light hypothesis',r['corrected_active'],r['radius'])]:
   if not all((a,rr,r['duration'],r['move'])):continue
   a,d,rad,move=map(float,(a,r['duration'],rr,r['move']))
   if min(a,d,rad,move)<=0:continue
   x={'id':r['id'],'layer':layer,'active':a,'s':d,'m':rad,'one':a*d,'move_multiplier':move}
   assert math.isclose(a*min(1,d/.25),a) or d<.25
   for T in Q:out.append(dict(x,case='guaranteed_stationary',check_or_success_s=T,check_success_p=1,offset_m='',velocity_m_s='',contact_s='',hit_probability='',tail_inclusive_damage='',at_most_one='',stationary_damage_s=a*min(1,d/T),expiry_gated_damage_s=''))
   for tau,p in [(0.5,1),(1,.6),(2,.5),(4,.25)]:
    for offset in (0,1.2,2.4,3.2,4):
     for base in (4,6):
      velocity=base*move
      C,P,total,once=pass_total(a,d,rad,offset,velocity,tau,p)
      assert 0<=P<=1 and total>=once-1e-7 and (offset<rad or total==0)
      out.append(dict(x,case='periodic_contact_scenario',check_or_success_s=tau,check_success_p=p,offset_m=offset,velocity_m_s=velocity,contact_s=C,hit_probability=P,tail_inclusive_damage=total,at_most_one=once,stationary_damage_s=a*cdf(d,tau,p),expiry_gated_damage_s=expiry_gated(a,d,tau,p)))
 assert out
 with open(dest,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
 print(len(out),'rows; 0 observed game')
if __name__=='__main__':
 p=argparse.ArgumentParser(__doc__);p.add_argument('src');p.add_argument('dest');a=p.parse_args();test();run(a.src,a.dest)
