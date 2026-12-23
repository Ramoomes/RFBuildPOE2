#!/usr/bin/env python3
"""Offline Kitava Spirit selector, Python stdlib. All thresholds from the finite ordinary candidate menu; no prices/automatic gear assumptions."""
import sys,json,itertools,math,functools,collections,argparse
from pathlib import Path
from dataclasses import dataclass,field
D=json.loads((Path(__file__).parent/'gem_data.json').read_text())
N={'T':'Time of Need','W':'Withering Presence','O':'Overwhelming Presence','F':"Alchemist's Boon",'P':'Mana Remnants','B':'Blasphemy','D':'Despair','E':'Enfeeble','L':'Temporal Chains','R':'Radiance'}
ROLES=('clear','boss','survival','recovery','mana','first','universal')
# Normalized to exact decimal half-up rounding for nonnegative numbers (PoB round). Global efficiency and ordinary B quality add, not multiply.
def reserve(flat,eff=0,q=0,height=0):
 den=200+2*eff+q; num=flat*(280 if height else 200)
 return (2*num+den)//(2*den)
@dataclass(frozen=True)
class Input:
 level:int=61; spirit:int=100; strength:int=100; dexterity:int=30; intelligence:int=72; target:int=61; tier:int=3
 spirit_gem:int=20; skill_gem:int=20; sockets:int=2; radiance_free:int=0; eff:int=0; quality:int=0; blackflame:bool=False; chaos_secondary:bool=False
 used:tuple=(0,0,0); allow_flask:bool=False; allow_pickup:bool=False; hazard:str=''; host_slots:dict=field(default_factory=dict); gem_limits:dict=field(default_factory=dict); map_mode:bool=True; denied:tuple=(); curse_bonus:int=0; owned_gems:dict=field(default_factory=dict); owned_supports:tuple=()
 def validate(self):
  if min(self.strength,self.dexterity,self.intelligence,self.spirit,self.target,*self.used)<0 or self.level not in range(1,101) or self.target not in range(1,101) or self.eff<0 or self.quality not in range(21) or self.tier not in range(6) or self.sockets not in range(6) or self.radiance_free not in range(6) or len(self.used)!=3 or self.spirit_gem not in range(21) or self.skill_gem not in range(21): raise ValueError('Invalid resource input')
  if any(n not in D for n in self.denied) or not 0<=self.curse_bonus<=10:raise ValueError('Unknown denied name or curse bonus')
  if any(n not in N.values() or not isinstance(vals,list) or any(type(j)!=int or not 1<=j<=20 for j in vals) for n,vals in self.owned_gems.items()) or any(n not in D or n in N.values() for n in self.owned_supports):raise ValueError('Unknown owned gem or invalid literal level list')
  if any(n not in N.values() or v<0 or v>20 for n,v in self.gem_limits.items()) or any(n not in N.values() or v not in range(6) for n,v in self.host_slots.items()):raise ValueError('Invalid per-skill constraints')
def gemlevel(u,n):
 if n in u.denied:return 0
 cut=u.skill_gem if n in ('Enfeeble','Despair','Temporal Chains') else u.spirit_gem;limit=u.gem_limits.get(n,20);return max([0]+[x[0] for x in D[n]['levels'] if x[0]<=limit and (x[0]<=cut or x[0] in u.owned_gems.get(n,[])) and x[1]<=u.level and all(x[2+i]<=a for i,a in enumerate((u.strength,u.dexterity,u.intelligence)))])
def colour(n): return max(range(3),key=D[n]['reqPct'].__getitem__)
def middle(n,lv,stat):return D[n]['values'][lv-1][str(1+D[n]['stats'].index(stat))]
def cap(n,lv): return middle(n,lv,'skill_curses_cannot_apply_to_targets_above_level') or 999
def levtxt(k,l):return f'{N[k]} {l}'
# Under neutral efficiency, per-host flat costs are additive. At nonzero efficiency/quality/Heightened test all distinct placements and keep cheapest legal mapping.
@functools.lru_cache(maxsize=16000)
def place(hosts, extras, eff, q):
 # hosts=(slot count, base, isB, hasHeightened); returns minimum total cost and host indices for each extra
 def totals(h):return sum(reserve(b,eff,q if bb else 0,hh) for _,b,bb,hh in h)
 if not extras:return totals(hosts),()
 if sum(h[0] for h in hosts)<len(extras):return 99999,()
 if not eff and not q and not any(h[3] for h in hosts):
  poss=tuple(i for i,h in enumerate(hosts) for _ in range(h[0]))[:len(extras)]
  return sum(h[1] for h in hosts)+sum(extras),poss
 best=(99999,());v=extras[0];seen=set()
 for i,h in enumerate(hosts):
  if h in seen or h[0]<1:continue
  seen.add(h);new=hosts[:i]+((h[0]-1,h[1]+v,h[2],h[3]),)+hosts[i+1:];cost,path=place(new,extras[1:],eff,q)
  if cost<best[0]:best=(cost,(i,)+path)
 return best
def records(u:Input):
 u.validate(); skills={k:gemlevel(u,n) for k,n in N.items() if k!='R'}
 attr=(u.strength,u.dexterity,u.intelligence)
 capslots=lambda k:u.host_slots.get(N[k],u.sockets)
 can=lambda n:n not in u.denied and (D[n]['tier']<=u.tier or n in u.owned_supports)
 cd=next((n for n in ('Cooldown Recovery II','Cooldown Recovery I') if can(n)),None)
 dur=next((n for n in ('Prolonged Duration II','Prolonged Duration I') if can(n)),None)
 opt=lambda n:(None,)+tuple(n+' '+s for s in ['I','II'] if can(n+' '+s))
 hazard=({'freeze':'Warm Blooded','shock':'Strong Hearted','ignite':'Cool Headed'}).get(u.hazard)
 extras=[]
 for v,m,c,h,z in itertools.product(opt('Vitality'),opt('Clarity'),opt('Cannibalism') if u.map_mode else (None,),opt('Herbalism'),(None,hazard) if hazard and can(hazard) else (None,)):
  ns=tuple(n for n in (v,m,c,h,z) if n)
  if sum(D[n]['levels'][0][5] for n in ns)>u.spirit*max(1,(100+u.eff+10)/100)+4:continue
  cnt=tuple(sum(colour(n)==i for n in ns) for i in range(3));extras.append((ns,tuple(D[n]['levels'][0][5] for n in ns),cnt,(int(bool(v))+(v=='Vitality II'),0 if not m else 30 if m.endswith(' I') else 50,0 if not c else 2 if c.endswith(' I') else 3,0 if not h else 30 if h.endswith(' I') else 50,int(bool(z)))))
 hs=[k for k in 'TWOF P'.replace(' ','') if skills[k] and (k!='F' or u.allow_flask) and (k!='P' or u.allow_pickup and u.map_mode)]
 best={}
 def choose(name):return name if D[name]['tier']<=u.tier else None
 for flags in itertools.product((0,1),repeat=len(hs)):
  fixed=[k for k,y in zip(hs,flags) if y];base30=len(fixed)*30
  if reserve(30,u.eff)*len(fixed)>u.spirit:continue
  for curse in ['']+([k for k in 'DEL' if skills[k] and (k!='D' or u.blackflame or u.chaos_secondary)] if skills['B'] and capslots('B') else []):
   for mastery in ([0,1] if curse=='D' and can('Chaos Mastery') else [0]):
    if curse and cap(N[curse],min(22,skills[curse]+u.curse_bonus+mastery))<u.target:continue
    for height in ([0,1] if curse and can('Heightened Curse') else [0]):
     for wide in ([0,1] if curse and any(can(n) for n in ('Magnified Area I','Magnified Area II')) else [0]):
      bmods=(['Chaos Mastery']*mastery+['Heightened Curse']*height+(['Magnified Area II' if can('Magnified Area II') else 'Magnified Area I'] if wide else []))
      if curse and 1+len(bmods)>capslots('B'):continue
      ks=fixed+(['B'] if curse else [])+(['R'] if u.radiance_free and u.level>=16 and 'Radiance' not in u.denied else [])
      for C,J in itertools.product(([0,1] if 'T' in fixed and cd and capslots('T') else [0]),([0,1] if 'W' in fixed and dur and capslots('W') else [0])):
       names={k:[] for k in ks}
       if C:names['T'].append(cd)
       if J:names['W'].append(dur)
       if curse:names['B']=[levtxt(curse,skills[curse])]+bmods
       hs2=tuple((u.radiance_free if k=='R' else capslots(k)-len(names[k]),0 if k=='R' else (60 if k=='B' else 30),k=='B',bool(height and k=='B')) for k in ks)
       if place(hs2,(),u.eff,u.quality)[0]>u.spirit:continue
       fixedcnt=tuple(sum(colour(n)==i for n in bmods+([cd] if C else [])+([dur] if J else [])) for i in range(3))
       for ns,amounts,cnt,(v,m,c,h,z) in extras:
        if any((cnt[i]+fixedcnt[i])*5+u.used[i]>attr[i] for i in range(3)):continue
        price,path=place(hs2,amounts,u.eff,u.quality)
        if price>u.spirit:continue
        # metric vector: separate qualitative/conditional axes. No assertion OP causes a faster first ignite in client.
        t='T' in fixed;w='W' in fixed;o='O' in fixed;F='F' in fixed;P='P' in fixed
        score=(int(t),int(w),int(o),int(curse=='D'),int(curse=='E'),int(curse=='L'),v,m,c,h,z,C,J,height,mastery,wide,int(F),int(P))
        prev=best.get(score)
        if prev and prev[0]<=price:continue
        groups={k:a.copy() for k,a in names.items()}
        for n,i in zip(ns,path):groups[ks[i]].append(n)
        text=' | '.join((N[k] if k=='R' else levtxt(k,skills[k]))+(' + '+' + '.join(g) if g else '') for k,g in groups.items() if k!='R' or g)
        best[score]=(price,text or 'Без резервирования',score)
 return list(best.values())
def objectives(s):
 t,w,o,d,e,l,v,m,c,h,z,C,J,H,M,A,f,p=s
 # No free Wither: represents availability only, not accumulated stacks. Curse condition eligibility already checked.
 return ((o,d,A,w,c,t,v,l,J,f), (d,w,H,M,t,C,v,J,m), (t,v,e,z,C,h,f,l), (v,t,C,c,h,f), (m,f,p,t,v), (o,t,C,v,w,l), (t,v>0,w,o,d,C,v,c,m,e,z,h,J,f))
def solve(u):
 r=records(u)
 if not r:return {},[]
 scores={name:max(r,key=lambda x:(objectives(x[2])[i],-x[0],-len(x[1]),x[1])) for i,name in enumerate(ROLES)}
 return scores,r
def steps(records):
 # Record every change of the best by objective as integer budget increases; distinct reservation thresholds only.
 rr=sorted(records,key=lambda x:x[0]);best=[None]*7;out=[]
 for cost,rows in itertools.groupby(rr,key=lambda x:x[0]):
  rows=list(rows)
  for i,name in enumerate(ROLES):
   prev=best[i];pool=rows+([prev] if prev else []);win=max(pool,key=lambda x:(objectives(x[2])[i],-x[0],-len(x[1]),x[1]));best[i]=win
   if win!=prev:out.append((cost,name,win[1]))
 return out
def front(records,kind='balanced'):
 # Exact non-dominance at the specified feasible budget over four DECLARED axes; separate other-scenario fronts/winners.
 def coords(r):
  t,w,o,d,e,l,v,m,c,h,z,C,J,H,M,A,f,p=r[2]
  return (o,int(d)*(1+H),w,v) if kind=='balanced' else (t*(1+C),v,c,h) if kind=='recovery' else (o,d,A,c)
 best={}
 for r in records:
  k=coords(r);old=best.get(k)
  if old is None or (r[0],len(r[1]),r[1])<(old[0],len(old[1]),old[1]):best[k]=r
 return [{'axes':k,'reserve':r[0],'links':r[1]} for k,r in sorted(best.items()) if not any(vv!=k and all(aa>=bb for aa,bb in zip(vv,k)) for vv in best)]

def pareto7(records):
 # Exact skyline of seven explicit scenario preferences at this budget; ties retain lowest reserve then smallest link count.
 rr={}
 for r in records:
  key=objectives(r[2]);old=rr.get(key)
  if old is None or (r[0],len(r[1]),r[1])<(old[0],len(old[1]),old[1]):rr[key]=r
 front=[];ret=[]
 # In lexicographically decreasing order, no later point can dominate an earlier kept point.
 for k in sorted(rr,reverse=True):
  if any(all(a>=b for a,b in zip(j,k)) for j in front):continue
  front.append(k);r=rr[k];ret.append({'reserve':r[0],'links':r[1],'signature':r[2]})
 return ret

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for n,v in [('level',61),('spirit',100),('strength',100),('dexterity',30),('intelligence',72),('target',61),('tier',3),('spirit-gem',20),('skill-gem',20),('sockets',2),('radiance-free',0),('eff',0),('quality',0),('lose-spirit',0),('lose-int',0),('lose-eff',0),('lose-str',0),('lose-dex',0),('lose-sockets',0),('lose-curse-bonus',0),('curse-bonus',0)]:p.add_argument('--'+n,type=int,default=v)
 for n in ['blackflame','chaos-secondary','lost-blackflame','allow-flask','allow-pickup','boss-no-adds','show-front','show-thresholds']:p.add_argument('--'+n,action='store_true')
 p.add_argument('--hazard',choices=('freeze','shock','ignite',''),default='');p.add_argument('--used',nargs=3,type=int,default=[0]*3,metavar=('STR','DEX','INT'),help='support attribute points already committed by NON-optimized skills');p.add_argument('--denied',nargs='*',default=[]);p.add_argument('--gem-limits',type=json.loads,default={});p.add_argument('--owned-gems',type=json.loads,default={},help='already-cut gems: exact list of held literal levels for each name, independent of Uncut');p.add_argument('--owned-supports',nargs='*',default=[]);p.add_argument('--host-slots',type=json.loads,default={})
 d=vars(p.parse_args());loss=[d.pop(k) for k in ('lose_spirit','lose_int','lose_eff','lose_str','lose_dex','lose_sockets','lose_curse_bonus')];lost_bf=d.pop('lost_blackflame');sf=d.pop('show_front');st=d.pop('show_thresholds');d['map_mode']=not d.pop('boss_no_adds');d['used']=tuple(d['used'])
 if any(i<0 for i in loss):p.error('loss must be nonnegative')
 out={}
 for state in ['before']+(['after_loss'] if any(loss) or lost_bf else []):
  if state=='after_loss':
   for k,i in zip(('spirit','intelligence','eff','strength','dexterity','sockets','curse_bonus'),loss):d[k]=max(0,d[k]-i)
   if lost_bf:d['blackflame']=False
   if loss[5]:d['host_slots']={k:max(0,v-loss[5]) for k,v in d['host_slots'].items()};d['radiance_free']=max(0,d['radiance_free']-loss[5])
  u=Input(**d);w,r=solve(u);out[state]={'case':state,'input':dict(d),'legal_metric_classes':len(r),'warning':'Used attributes of other links exceed budget; lower other supports before using even an empty result' if not r else 'Conditional scenario scores, not client measurements','roles':{k:{'reserved':v[0],'left':u.spirit-v[0],'links':v[1]} for k,v in w.items()},**({'pareto':{**{k:front(r,k) for k in ('balanced','recovery','clear')},'seven_roles':pareto7(r)}} if sf else {}),**({'thresholds':steps(r),'class_reservation_totals':sorted({x[0] for x in r})} if st else {})}
 print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
