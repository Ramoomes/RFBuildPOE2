"""Deterministic, no game/API. python budgets.py /path/to/base/archive /path/to/repo /path/to/base.log /path/to/output
Exhaustive within this named ordinary, q0 candidate set. Role order is explicitly a design choice, never a universal optimum.
"""
import sys,csv,json,itertools,collections,pathlib,xml.etree.ElementTree as ET
from pathlib import Path
A,R,F,O=map(Path,sys.argv[1:5]);O.mkdir(exist_ok=True,parents=True)
d=json.loads((R/'Research/v2.4/Spirit/gem_catalogue.json').read_text())
rows=list({j['level']:j for l in F.open() if l.startswith('SP41\t') for j in [json.loads(l.split('\t')[1])]}.values())
budgets=(60,90,100,120,148,160,175,200); res=[];counts=[]
for r in rows:
 L=r['level']; target=r['target'];maxT=3 if L==45 else (4 if L<=55 else 5)
 def lvl(n):return max([0]+[a[0] for a in d[n]['levels'] if a[1]<=L and a[2]<=r['Str'] and a[3]<=r['Dex'] and a[4]<=r['Int']])
 Lv={n:lvl(n) for n in ('Blasphemy','Despair','Time of Need','Withering Presence','Overwhelming Presence')}
 CL=Lv['Despair'];xa=ET.parse(next((A/'PoB_Practical').glob(f'*/*L{L:03}.xml')))
 def gate(n):return n=='Chaos Mastery' and 5 or d[n]['tier']
 def attr(n):return n=='Chaos Mastery' and 'INT' or d.get(n,{}).get('supportAttribute')
 fixed=collections.Counter(attr(e.get('nameSpec')) for g in xa.findall('Skills/SkillSet/Skill') if g.get('enabled')!='false' and g.get('label') not in ('Time of Need','Withering Presence','Despair','Blasphemy','Overwhelming Presence') for e in g.findall('Gem') if e.get('enabled')!='false')
 limits={a.upper():r[a]//5 for a in ('Str','Dex','Int')}
 rolelambda={
 'campaign':lambda a:(a['T'],a['W'],a['V']>0,a['C']>0,a['V'],a['C']),
 'auto_damage':lambda a:(a['D'],a['W'],a['height'],a['mastery'],a['T'],a['area']),
 'clear':lambda a:(a['T'],a['O'],a['D'],a['C']>0,a['W'],a['area'],a['V'],a['C']),
 'survival':lambda a:(a['T'],a['V'],a['W'],a['C'],a['H']),
 'boss':lambda a:(a['T'],a['D'],a['W'],a['height'],a['mastery'],a['V'],a['M']),
 'mana':lambda a:(a['T'],a['M'],a['W'],a['V'],a['D'])}
 rolebest={};nlegal=0
 for T,W,OP,D in itertools.product(range(2),repeat=4):
  if not any([T,W,OP,D]):continue
  cdr='Cooldown Recovery II' if maxT>=4 else 'Cooldown Recovery I';dur='Prolonged Duration II'
  for area,mastery,height in itertools.product(range(2),repeat=3):
   if not D and (area or mastery or height):continue
   if D and not(Lv['Blasphemy'] and CL):continue
   if (mastery or height) and maxT<5:continue
   cap=d['Despair']['details']['statLevels'][CL+mastery-1]['4'] if D else 0
   if D and cap and target>cap:continue
   # Only 3 unlocked sockets assumed for Blasphemy scenario, check them in game. One of them is the curse itself.
   if D+area+mastery+height>3:continue
   bcost=60*D+24*height
   for V,C,M,H in itertools.product(range(3),repeat=4):
    extras=[];cost=30*(T+W+OP)+bcost
    for name,idx in [('Vitality',V),('Cannibalism',C),('Clarity',M),('Herbalism',H)]:
     if idx:
      gem=name+(' I' if idx==1 else ' II');extras.append(gem);cost+=d[gem]['levels'][0][5]
    if cost>200 or any(gate(n)>maxT for n in extras):continue
    # Conservative caps: T or W use one occupied utility + one ordinary open socket; OP can host two. No expensive sockets.
    places=(['T']*T)+(['W']*W)+(['O']*(2*OP))
    if len(extras)>len(places):continue
    required=fixed+collections.Counter(attr(n) for n in extras+([cdr]*T)+([dur]*W)+(['Magnified Area II']*area)+(['Heightened Curse']*height)+(['Chaos Mastery']*mastery))
    if any(required[k]>v for k,v in limits.items()):continue
    groups=[];speclist={'T':[f'Time of Need {Lv["Time of Need"]}',cdr] if T else [],'W':[f'Withering Presence {Lv["Withering Presence"]}',dur] if W else [],'O':[f'Overwhelming Presence {Lv["Overwhelming Presence"]}'] if OP else [],'D':[f'Blasphemy {Lv["Blasphemy"]}',f'Despair {CL}'] if D else []}
    for s,g in zip(places,extras):speclist[s].append(g)
    speclist['D']+=['Magnified Area II']*area+['Chaos Mastery']*mastery+['Heightened Curse']*height
    links=' | '.join(' + '.join(v) for v in speclist.values() if v)
    flags=dict(T=T,W=W,O=OP,D=D,V=V,C=C,M=M,H=H,height=height,mastery=mastery,area=area)
    nlegal+=1
    for budget in budgets:
     if cost>budget:continue
     for role,fn in rolelambda.items():
      k=(budget,role);sc=fn(flags)+(-cost,-sum(map(len,speclist.values())))
      if k not in rolebest or sc>rolebest[k][0]:rolebest[k]=(sc,dict(level=L,assumed_uncut_support_tier=maxT,zone=target,role=role,available=budget,reserved=cost,free=budget-cost,actual_baseline_spirit=r['Spirit'],links=links,despair_effective=CL+mastery if D else '',despair_max_enemy='uncapped' if D and not cap else cap if D else '',vitality_base_life_pct_s=V,life_on_kill_pct=[0,2,3][C],increased_mana_regen_pct=[0,30,50][M],increased_life_flask_recovery_pct=[0,30,50][H],threshold_less_pct=-d['Overwhelming Presence']['details']['statLevels'][Lv['Overwhelming Presence']-1]['2'] if OP else 0))
 res.extend(v[1] for v in rolebest.values());counts.append((L,nlegal))
with (O/'Spirit_budget_roles.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=res[0]);w.writeheader();w.writerows(res)
(O/'Budget_counts.json').write_text(json.dumps(dict(counts),indent=2))
assert len(res)==len(rows)*8*6 and all(0<=z['reserved']<=z['available'] for z in res)
