"""Independent movement and boss-uptime scenario calculator; never estimates actual Radiance pulse cadence."""
import argparse,csv,math
from pathlib import Path
from contact_kernel import cdf,pass_total,test
DURATIONS=(.25,.5,1,2,3,4,5,6,8)
def wilson(k,n,z=1.95996398454):
 assert 0<=k<=n and n>0
 p=k/n; q=1+z*z/n
 m=(p+z*z/(2*n))/q; e=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/q
 return max(0,m-e),min(1,m+e)
def after_ramp_mean(active, duration, success, start, horizon):
 """First guaranteed success at start, next exactly every success seconds. No interpolated ramp."""
 assert min(duration,success,horizon)>0 and start>=0
 t=horizon-start
 if t<=0:return 0.
 full=int(t//success);tail=t-full*success
 return active*(full*min(duration,success)+min(duration,tail))/horizon
def repeating_boss(rate, duration, period, phase, horizon, curse_seconds):
 """Integrate strongest Ignite under explicit time-varying enemy-taken multipliers.
    rate: list of (time, stacks-indicated rate), updated only at successful Ignite application.
    Not applicable to target damage-taken debuffs that affect already active Ignite; report
    separately as a snapshot bound and do not call a live timing result.
 """
 hits=[]
 for k in range(int(horizon/period)+1):
  t=k*period+phase
  if t>=horizon:break
  a=next(v for x,v in reversed(rate) if x<=t);hits.append((t,min(t+duration,horizon),a))
 breaks=sorted({0.,horizon,*[u for t,w,a in hits for u in (t,w)]})
 return sum((v-u)*max([a for t,w,a in hits if t<=u<w] or [0]) for u,v in zip(breaks,breaks[1:]))/horizon
def synthetic_pass(A,D,R,move,tau,p):
 # Fixed common encounter quadrature, each sample represents distance from route, not real pack shape.
 offsets=((0.6,.25),(1.8,.35),(3,.25),(4.2,.15))
 hits=0;ds=0
 for off,w in offsets:
  _,pp,d,_=pass_total(A,D,R,off,5.5*move,tau,p);hits+=w*pp;ds+=w*d
 return hits,ds
def run(src,dst):
 with open(src,encoding='utf-8-sig') as f: rows=list(csv.DictReader(f))
 res=[]
 for r in rows:
  tag=r['id']; active,dur,rad,move=map(float,(r['active'],r['duration'],r['radius'],r['move']))
  for tau,p in ((.5,1),(1,.5),(2,.5),(4,.25)):
   h,d=synthetic_pass(active,dur,rad,move,tau,p)
   res.append([tag,r['model'],'short-pass',tau,p,h,d,'','','', 'illustrative mixture; meters per second and periodic check assumptions'])
  for ip in DURATIONS:
   for horizon in (8,20,45):
    for phase in (0,ip/2):
     d=after_ramp_mean(active,dur,ip,phase,horizon)
     res.append([tag,r['model'],'stationary',ip,1,'',d,horizon,phase, min(1,dur/ip), 'guaranteed successful cadence; output DPS across specified horizon'])
 with open(dst,'w',newline='') as f:
  w=csv.writer(f);w.writerow(['id','model','scenario','interval_seconds','check_success_p','one_pass_success','expected_damage_or_horizon_dps','horizon_seconds','initial_delay_seconds','steady_uptime','interpretation']);w.writerows(res)
def verify():
 test()
 assert math.isclose(after_ramp_mean(100,1,2,0,8),50)
 assert math.isclose(after_ramp_mean(100,1,2,0,7),400/7)
 assert math.isclose(after_ramp_mean(100,3,2,0,8),100)
 assert math.isclose(after_ramp_mean(100,3,2,1,8),87.5)
 assert math.isclose(repeating_boss([(0,100)],3,2,1,8,0),87.5)
 p,d=synthetic_pass(100,3,3.7,1.269,2,.5);assert 0<p<1 and d>0
 assert round(wilson(0,30)[1],3)==.114
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('src',nargs='?');a.add_argument('dst',nargs='?');x=a.parse_args();verify()
 if x.src:run(x.src,x.dst)
 print('encounter-model tests passed')
