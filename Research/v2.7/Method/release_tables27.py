#!/usr/bin/env python3
from pathlib import Path
import sys,csv,json,re,collections
V=Path(sys.argv[1]);D=V/'root';G=V/'repo';R=G/'Research/v2.7'
def l(p,tag='REOPEN24'):
 return [json.loads(x.split('\t',1)[1]) for x in p.read_text().splitlines() if x.startswith(tag+'\t')]
def pair(directory,name,tag='REOPEN24'):
 s=l(directory/f'{name}_stable.log',tag);d=l(directory/f'{name}_dev.log',tag)
 assert len(s)>0 and s==d,(name,len(s),len(d))
 return s
def csvfile(path,rows):
 cols=list(dict.fromkeys(k for a in rows for k in a))
 with path.open('w',newline='') as f:
  w=csv.DictWriter(f,cols,lineterminator='\n');w.writeheader();w.writerows(rows)
selected=pair(D/'logs','finalists'); extra=pair(D/'logs','sidecar'); historic=pair(V/'seed','historic'); reactive=pair(V/'blind','solerai','EQUIP26')
sel={q['id']:q for q in selected+extra}
conditional=collections.defaultdict(dict)
for x in reactive:conditional[x['id']][x['scenario']]={'native_active':x['native_active'],'external_light':x['external_light'],'duration':x['native_duration']}
historical=l(D/'logs'/'ferocity_stable.log');tested=l(D/'logs'/'legal_ferocity_stable.log')
tech=l(D/'logs'/'technical_stable.log');joint=l(D/'logs'/'joint_stable.log')
observed=l(V/'routes'/'route_staged_stable.log')
time=l(V/'rare'/'tl_stable.log')
fresh={q['path']:q for q in json.loads((V/'routes/Route_Manifest.json').read_text())}
og={r['id'].split('_')[0]:r for r in observed if r['id'].endswith('_BASE')}
qual=[]
for r in observed:
 k=fresh[r['id']];p=og[r['id'].split('_')[0]]
 gt={ 'same_native_point_count':r['points']==p['points'],'meets_attributes':all(a>=b for a,b in zip(r['attributes'],r['required'])),
      'same_or_better_resistances':all(a>=b for a,b in zip(r['resists'],p['resists'])),'legal_spirit':r['spirit']>=0,'rune_gate':not r['illegal']}
 qual.append(dict(case=r['id'],level=k['level'],socket=k['socket'],removed=';'.join(map(str,k['removed'])),added=';'.join(map(str,k['added'])),legal=all(gt.values()), checks=json.dumps(gt,separators=(',',':')),points=r['points'],base_points=p['points'],native=r['active'],Light=r['light'],duration=r['duration'],single=r['light']*r['duration'],radius=r['radius'],ehp=r['ehp'],depleted=r['pools']['drained']['Physical'],regen=r['regen'],spirit=r['spirit'],resist='/'.join(map(str,r['resists'])),delta_dps=r['light']-p['light'],delta_ehp=r['ehp']-p['ehp'],source_snapshot='unchanged stage config'))
metrics=['Light','single','radius','ehp','depleted','regen']
front=[x for x in qual if x['legal'] and not any(y['level']==x['level'] and y['legal'] and all(y[k]>=x[k] for k in metrics) and any(y[k]>x[k] for k in metrics) for y in qual)]
csvfile(R/'Verification/Stage_Routes_Summary.csv',qual)
csvfile(R/'Verification/Stage_Route_Pareto.csv',front)
alln=[('old_glove_or_missing_craft_control',q) for q in historical]+[('corrected_design',q) for q in tested]+[('technical_joint',q) for q in tech]+[('ordinary_joint',q) for q in joint]+[('Time-Lost clean',q) for q in time]+[('Historic no-unknown fixture',q) for q in historic]
def pack(z):
 r=z['pools']; base=sel['F00']
 return dict(id=z['id'],native_stable=z['active'],native_dev=z['active'],Light_active=z['light'],Light_one=z['light']*z['duration'],radius=z['radius'],duration=z['duration'],
             EHP=z['ehp'],Phys_Ward0=r['reference']['Physical'],Phys_Mana0_Ward0=r['noMana']['Physical'],Phys_ES0_Ward0=r['noES']['Physical'],
             Phys_drained=r['drained']['Physical'],Phys_full=r['full']['Physical'],Fire_drained=r['drained']['Fire'],Cold_drained=r['drained']['Cold'],Lightning_drained=r['drained']['Lightning'],Chaos_drained=r['drained']['Chaos'],
             regen=z['regen'],res='/'.join(map(str,z['resists'])),points=z['points'],asc=z['asc'],attrs='/'.join(map(str,z['attributes'])),required='/'.join(map(str,z['required'])),Spirit_free=z['spirit'],
             mechanics=json.dumps(conditional.get(z['id'],{}),separators=(',',':')),damage_delta_F00=z['light']-base['light'],damage_pct_F00=100*(z['light']/base['light']-1),defence_delta_F00=r['drained']['Physical']-base['pools']['drained']['Physical'],
             pricing='exact basket unobserved',avg_T3=z['light']*min(1,z['duration']/3),avg_T5=z['light']*min(1,z['duration']/5),avg_T8=z['light']*min(1,z['duration']/8))
for x in selected+extra:assert x['asc']==8 and x['points']<=123 and not x['illegal'] and x['spirit']>=0 and all(a>=b for a,b in zip(x['attributes'],x['required'])),x['id']
rows=[pack(x) for x in selected+extra]
csvfile(R/'Finalists.csv',rows)
csvfile(R/'Verification/Reactive_Paired.csv',[{k:v for k,v in x.items() if k not in {'gear','skills'}} for x in reactive])
full=[q for q in rows if q['res']=='90/90/90/75' and not q['id'].startswith(('TX','TL27_Capped'))]
S=['Light_active','Light_one','radius','EHP','Phys_drained','regen']
def non_dominated(q,group):
 return not any(all(p[k]>=q[k] for k in S) and any(p[k]>q[k] for k in S) and p['points']<=q['points'] for p in group)
csvfile(R/'Verification/Practical_Pareto.csv',[q for q in full if non_dominated(q,full)])
# Include duplicate scenario labels as rows, not as independent underlying tested mechanics.
cov=dict(ordinary_sockets=60,stage_host_rows=960,stage_native_reopens=len(observed),stage_passes=sum(x['legal'] for x in qual),stage_front=len(front),historical_exact_public_seeds=2,historical_native_cases_each_engine=len(historic),heroic_seed_tests_no_old_controls=8,undying_current_confirmed_seed_maps=0,Time_Lost_factored_sets=3715,Time_Lost_static_pairs=222900,Time_Lost_root_native_reopens=len(time),raw_control_cases=len(historical),corrected_ferocity_reopens=len(tested),technical_combo_reopens=len(tech),joint_glove_routes_reopens=len(joint),independent_route_track_cases=202,independent_route_legal=126,independent_route_stage_front=66,matched_finalists=12,matched_late_sidecars=4,new_blind_event_sim_rows=1080)
(R/'Verification/Evidence_Scope.json').write_text(json.dumps(cov,indent=2)+'\n')
p=G/'Research/progression.csv'
if not any(ln.startswith('2.7,') for ln in p.read_text().splitlines()):
 with p.open('a',newline='') as f:
  w=csv.writer(f,lineterminator='\n')
  for z in rows:
   for k,m in [('native_stable','native'),('Light_active','Light model')]:
    w.writerow(['2.7',z['id'],'Stable 0.27.0 / Dev fe64d19f '+m,'L83 Pinnacle',round(z[k],4),round(z[k]*z['duration'],3),round(z['duration'],8),z['radius'] if m.startswith('Light') else '',round(z['EHP'],3),z['Phys_Ward0'],z['pricing']])
print(json.dumps(cov))
