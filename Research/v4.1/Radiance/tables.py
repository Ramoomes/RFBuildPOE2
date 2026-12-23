from pathlib import Path
import csv,itertools,collections,json,math
P=Path(__file__).parent
def rows(f,dl='\t'):
 with f.open() as h:return list(csv.DictReader(h,delimiter=dl))
def write(name,r):
 with (P/name).open('w') as h:
  w=csv.DictWriter(h,fieldnames=list(r[0]));w.writeheader();w.writerows(r)
D={r['name']:r for r in rows(P/'Catalog.csv',',')}
slots=[]; scenarios=[]; summ=[];replays=[]
for eng in ['stable','dev']:
 for l in (P/f'replay_{eng}.log').read_text().splitlines():
  if not l.startswith('ROW '):continue
  r=json.loads(l[4:]);replays.append(dict(engine=eng,**{k:r[k] for k in ['id','l','target','effLevel']},links='|'.join(r['links']),**{m+'_'+k:v for m in ['model','native'] for k,v in r[m].items()}))
assert len(replays)==120
r1=[r for r in replays if r['engine']=='stable'];r2=[r for r in replays if r['engine']=='dev']
for a,b in zip(r1,r2):
 assert all(a[k]==b[k] for k in a if k!='engine'),(a,b)
write('Dual_Engine_Replay.csv',replays)
for l in range(45,91,5):
 data=rows(P/f'l{l}.tsv'); b=data[0]; d={frozenset(r['links'].split('|')):r for r in data}; key=lambda r,k:float(r[k])
 ig='Ignite II' if l<55 else 'Ignite III';s='Searing Flame III';ar='Magnified Area II';ef='Eternal Flame II';fa='Fire Attunement';sw='Swift Affliction II';fm='Fire Mastery'
 for profile,order in [('Long_one_pass',[ig,s,ef,ar,fa]),('Mapping_fast',[ig,s,ar,fa,sw]),('Close_refresh',[ig,s,sw,ar,fa]),('Wide_first_contact',[ig,ar,fa,sw,ef]),('Rare_attrition',[ig,s,ef,fa,ar])]:
  for n in range(1,6):
   seg=order[:n];r=d[frozenset(seg)];spec='|'.join(seg)
   slots.append(dict(level=l,profile=profile,open_sockets=n,order=spec,exact_uncut_tiers='|'.join(D[x]['tier'] for x in seg),modeled_active=r['active'],model_one=r['capacity'],duration=r['duration'],model_radius=r['radius'],pob_faux_hit_chance_not_live=r['proxy'],gem_gate='requires actual open sockets; zone/item tier, not a character lock or guaranteed drop'))
 for k in ['Long','Fast','Close']:
  r=next(r for r in r1 if r['id']==f'L{l:03}_{k}' and r['target']=='None')
  summ.append(dict(level=l,profile=k,actual_links=r['links'],model=r['model_active'],percent_vs_historical=100*(r['model_active']/float(b['active'])-1),native=r['native_active'],radius=r['model_radius'],duration=r['model_duration'],capacity=r['model_capacity'],first_ignite_delay_observed='UNKNOWN'))
  for delay in [0,.5,1.5]:
   for t in [1,2,3,5,10]:
    scenarios.append(dict(level=l,profile=k,assumed_time_to_first_success_s=delay,horizon_s=t,one_success_no_refresh_damage=min(r['model_capacity'],r['model_active']*max(0,t-delay)),always_refreshed_upper_damage=r['model_active']*max(0,t-delay),live='NO'))
write('Socket_Progressions.csv',slots);write('Finalist_Results.csv',summ);write('One_pass_bounds.csv',scenarios)
# numeric extrema among regular tier-eligible core, not a global ranking (geometry and on-kill utility are not fungible)
front=[]
for l in range(45,91,5):
 g=4 if l<55 else 5
 rs=rows(P/f'l{l}.tsv')
 for n in range(1,6):
  choices=[r for r in rs if r['links'] not in ('EMPTY','BASE') and len(r['links'].split('|'))==n and all(0<int(D[a]['tier'])<=g for a in r['links'].split('|')) and float(r['spiritFree'])>=0 and all(float(r[i])>=float(r['req'+i]) for i in ['str','dex','int'])]
  for name,rank in [('active_then_radius',('active','radius','capacity')),('capacity_then_radius',('capacity','radius','active')),('radius_then_active',('radius','active','capacity'))]:
   win=max(choices,key=lambda r:tuple(float(r[k]) for k in rank))
   front.append(dict(level=l,sockets=n,objective=name,links=win['links'],active=win['active'],one_ignite=win['capacity'],radius=win['radius'],proxy=win['proxy']))
write('Numeric_Extrema.csv',front)
