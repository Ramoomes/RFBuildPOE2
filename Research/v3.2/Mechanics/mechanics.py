"""Recompute MODEL outputs from verified v3.1 data, Python 3.9+. No game/server calls.
python mechanics.py <Kitava_RF_v3.1_full.zip> <output-dir>
Threshold experiments: one phase U[0,tau); equally spaced opportunities of chosen weight.
No random chance to Ignite for a non-hit; validate the weight/period in game separately.
"""
import csv, math, zipfile, io, argparse, hashlib, heapq, json
from pathlib import Path
def rows(z,p):
    return list(csv.DictReader(io.StringIO(z.read(p).decode('utf-8-sig'))))
def save(p,r):
    with p.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
def chord(r,y,v):
    return 0. if abs(y)>=r else 2*math.sqrt(r*r-y*y)/v
def phase_threshold(tau,g,h=50,expiry=8):
    assert tau>0 and g>0 and expiry>0
    n=math.ceil(h/g-1e-12)
    return math.inf if (n-1)*tau >= expiry-1e-12 else (n-1)*tau
def pos(x):return max(0,x)
def phase_window(window,contact,dps,dur,tau,g):
    a=phase_threshold(tau,g)
    if not math.isfinite(a):return 0.,0.
    b=min(a+tau,contact,window)
    if b<=a:return 0.,0.
    # Integrate min(max(W-first,0),D) on a..b over uniform first-time candidate.
    def F(x): return (pos(x)**2-pos(x-dur)**2)*0.5
    return (b-a)/tau,dps*(F(window-a)-F(window-b))/tau
def life_flow(life,regen,dot,hit,period,extra,every,duration=180):
    # All inputs already post-mitigation. No EHP, block chance, kills, charm, flask,
    # Time of Need, recharge, Mana/ES or Ward in the guaranteed baseline.
    L=life; m=L; prev=0
    times={duration:0}
    for h,t0,it in ((hit,1,period),(extra,every,every)):
        if not h:continue
        for t in range(t0,duration+1,it):times[t]=times.get(t,0)+h
    for t,h in sorted(times.items()):
        net=regen-dot
        if net<0 and L+net*(t-prev)<=0:return False,prev+L/(-net),0.,0.
        L=min(life,L+net*(t-prev));L-=h
        if L<=0:return False,t,0.,0.
        m=min(m,L);prev=t
    return True,None,m,L
def clear(layout,r,v,dps,dur,tau,g,hp,hops=1,phases=96):
    # Fixed geometry, single visit, independent of corpse explosion. No after-death copies.
    # Aggregate over phase; injection stops when target leaves the circle. On max one Ignite
    # per target we may discard later applications but never count simultaneous equal stacks.
    ed=[[j for j,b in enumerate(layout) if j!=i and math.dist(a,b)<=1.5+1e-9] for i,a in enumerate(layout)]
    allr=[]
    n=phase_threshold(tau,g)
    for k in range(phases):
        phi=(k+.5)*tau/phases
        first=[math.inf]*len(layout);src=[-1]*len(layout);q=[]
        for i,(x,y) in enumerate(layout):
            if abs(y)>=r or not math.isfinite(n):continue
            half=math.sqrt(r*r-y*y);start=max(0,(x+5-half)/v);end=(x+5+half)/v
            a=phi+max(0,math.ceil((start-phi)/tau-1e-12))*tau+n
            if a<end+1e-9 and a<=5:heapq.heappush(q,(a,0,i))
        while q:
            t,dep,i=heapq.heappop(q)
            if t>5 or t>=first[i]:continue
            first[i]=t;src[i]=dep
            if dep<hops and dur>=.5 and hp/dps>.5:
                for j in ed[i]:heapq.heappush(q,(t+.5,dep+1,j))
        allr.append([sum(dps*max(0,min(dur,w-at))>=hp-1e-8 for at in first) for w in (1,3,5)]+[sum(d>0 for d in src),sum(math.isfinite(d) for d in first),sum(not math.isfinite(d) for d in first)])
    return [sum(a[i] for a in allr)/phases for i in range(6)]
def test():
    assert phase_threshold(.5,10)==2 and math.isinf(phase_threshold(2,10))
    assert phase_window(3,3,100,5,.5,10)==(1.,75.)
    assert phase_window(1,.5,100,5,.5,25)==(0.,0.)
    assert phase_window(5,5,100,.5,.5,50)==(1.,50.)
    assert life_flow(100,5,10,0,1,0,1)==(False,20.,0.,0.)
    assert life_flow(100,5,5,0,1,0,1)==(True,None,100,100)
    assert life_flow(100,0,0,100,1,0,1)==(False,1,0.,0.)
    assert chord(3,3,5)==0
    # No neighbours, no copied damage; fixed source cannot hop after its death.
    for hp in (30,100):
        assert clear([(0,0),(8,0)],3,3,100,4,.4,50,hp,0)==clear([(0,0),(8,0)],3,3,100,4,.4,50,hp,2)
    assert clear([(0,0),(.5,0)],3,3,100,4,.4,50,30,2)[3]==0
def main():
    ap=argparse.ArgumentParser();ap.add_argument('archive',type=Path);ap.add_argument('out',type=Path);args=ap.parse_args()
    out=args.out;out.mkdir(exist_ok=True,parents=True);z=zipfile.ZipFile(args.archive)
    sha=hashlib.sha256(args.archive.read_bytes()).hexdigest()
    assert sha=='8b66404e6a4f43582fb37329c2b0b239eb2d3bf4cb2cecf4115ae810057764c4'
    sy=rows(z,'Research/v3.1/Synergy/Native_AB.csv');prot=rows(z,'Research/v3.1/Protected/Measurements.csv');bd=rows(z,'Research/v3.1/Ladder/Bridge_Ladder.csv')
    sy=[a for a in sy if a['id'].endswith(('staff_exact','shield_exact','shield_Crackle','shield_wildLength'))]
    src=[]
    for a in sy:
        if a['mode']!='Pinnacle':continue
        src.append(dict(id=a['id'],src='Synergy/Native_AB',level=int(a['level']),native=float(a['nativeActive']),dps=float(a['model']),dur=float(a['duration']),r=float(a['radius']),move=float(a['move']),life=float(a['life']),regen=float(a['regen']),dry=float(a['dry']),ehp=float(a['ehp']),res=a['res']))
    for a in prot:
        if a['id'] not in ('K31P_000','K31P_133','K31P_134','K31P_135','K31P_136'):continue
        src.append(dict(id=a['id'],src='Protected/Measurements',level=100,native=float(a['active_native']),dps=float(a['active_corrected']),dur=float(a['ignite_seconds']),r=float(a['radius_m_corrected']),move=float(a['speed_mult']),life=float(a['life']),regen=float(a['regen_s']),dry=float(a['phys_dry']),ehp=float(a['EHP']),res=a['resists_F_C_L_Ch']))
    for a in bd:
        if a['id'] not in ('BR31_Shield_F2_Fast','BR31_Shield_F4_Long','BR31_H117_R5Greater_Int','BR31_R7Safe_A','BR31_DeepFast_Witness6G'):continue
        src.append(dict(id=a['id'],src='Ladder/Bridge_Ladder',level=100,native=float(a['native_active']),dps=float(a['corrected_active']),dur=float(a['ignite_s']),r=float(a['radius']),move=float(a['move_factor']),life=float(a['life']),regen=float(a['recovery']),dry=float(a['depleted_physical']),ehp=float(a['ehp']),res=a['resists']))
    save(out/'Inputs_Pinnacle.csv',src);wind=[];stress=[];pack=[];cross=[]
    for s in src:
        for g in (5,10,12.5,17,25,50):
          for tau in (.25,.5,1,2):
           for y in (0,.8*s['r'],s['r']):
            for vbase in (3,5):
             v=vbase*s['move'];contact=chord(s['r'],y,v)
             for w in (.5,1,2,3,5):
              p,dmg=phase_window(w,contact,s['dps'],s['dur'],tau,g)
              wind.append(dict(id=s['id'],tau_assumed=tau,flammability_per_application_assumed=g,phase='uniform',expiry_assumed=8,offset_m=y,speed_m_s=v,contact_s=contact,elapsed_s=w,chance_from_phase_not_ignite_roll=round(p,6),mean_one_from_entry=round(dmg,3),one_after_success=round(s['dps']*min(w,s['dur']),3),full_one=round(s['dps']*s['dur'],3)))
        for label,dot,h,step,ex,et in [('no_income',0,0,1,0,10),('degen_300',300,0,1,0,10),('degen_375',375,0,1,0,10),('pulses_light',120,700,6,0,10),('pulses_heavy',270,1050,6,0,10),('burst_plus_recovery',160,600,4,1650,13),('critical_opening_hit',0,4000,181,0,10)]:
            alive,death,minimum,end=life_flow(s['life'],s['regen'],dot,h,step,ex,et)
            stress.append(dict(id=s['id'],scenario=label,dot_HP_per_s_post=dot,hit_post=h,period_s=step,first_hit_s=1,extra_hit_post=ex,extra_period_s=et,alive_180s=alive,time_to_zero_s='' if death is None else round(death,3),minimum_life=round(minimum,2),end_life=round(end,2)))
    ids={a['id']:a for a in src}
    for i,j in [('K31P_133','K31P_134'),('K31P_135','K31P_136')]:
        f,l=ids[i],ids[j];at=f['dps']*f['dur']/l['dps'];assert f['dur']<at<l['dur']
        cross.append(dict(fast=i,long=j,crossover_after_first_success_s=at,fast_full=f['dps']*f['dur'],long_full=l['dps']*l['dur'],long_three_seconds=l['dps']*min(3,l['dur'])))
    for a in sy:
        if a['mode']!='None':continue
        r=float(a['radius']);dps=float(a['model']);dur=float(a['duration']);move=float(a['move'])
        for name,layout in [('dense',[(.95*(i//3),.78*(i%3-1)) for i in range(12)]),('flank',[(.95*(i//3),1.52+.92*(i%3)) for i in range(12)]),('sparse',[(1.65*(i//3),1.87*(i%3-1)) for i in range(12)]),('solo',[(0,0)])]:
         for g in (10,25,50):
          for tick in (.25,.5,.8):
           for hp_label,mult in [('weak',.35),('magic_proxy',1.),('rare_proxy',2.5)]:
            hp=next(float(x['model']) for x in sy if x['id']==f"S31_{a['level']}_staff_exact" and x['mode']=='None')*mult
            for rule,hops in [('direct',0),('one_hop',1),('recursive_sensitivity',11)]:
             resolved=hops if ('staff_exact' in a['id'] or 'Crackle' in a['id'] or 'wildLength' in a['id']) else 0
             result=clear(layout,r,3.8*move,dps,dur,tick,g,hp,resolved)
             pack.append(dict(id=a['id'],level=a['level'],geometry=name,n=len(layout),threshold_increment_assumed=g,tau_assumed=tick,raw_target_HP=round(hp,3),enemy_class_synthetic=hp_label,spread_model=rule,one_ignite_max=1,samples=96,kills_1=result[0],kills_3=result[1],kills_5=result[2],propagated_by_5=result[3],any_seed_by_5=result[4],unignited_by_5=result[5]))
    save(out/'Windows_from_entry.csv',wind);save(out/'Protection_180s.csv',stress);save(out/'Crossover.csv',cross);save(out/'Pack_phase_threshold.csv',pack)
    print(json.dumps({'input_sha':sha,'profiles':len(src),'solo_windows':len(wind),'protected_scenarios':len(stress),'fast_long_pairs':len(cross),'pack_rows':len(pack),'invariants':'PASS'},indent=2))
if __name__=='__main__':test();main()

