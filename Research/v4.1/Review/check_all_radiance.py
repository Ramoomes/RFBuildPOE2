"""Compare independent fresh-load records to the optimizer-author full replay, matched scenario and source only."""
from pathlib import Path
import sys,json,csv,math
R,F=map(Path,sys.argv[1:]); ref={(a['engine'],a['id'],a['target']):a for a in csv.DictReader(F.open())}
rows=[]
for src in ('Radiance','MoreRadiance'):
 for target in ('None','Boss'):
  for e in ('dev','stable'):
   for l in (R/f'{src}_{target}_{e}.log').read_text().splitlines():
    if not l.startswith('V41_REVIEW '):continue
    x=json.loads(l[11:]);id=x['profile'].removesuffix('.xml')
    if id.startswith('Kitava-'):continue
    key=(e,id,target); b=ref[key]; n=x['native'];m=x['model']; d=x['defense'];vs={'native_active':n['active'],'native_capacity':n['one'],'native_duration':n['duration'],'native_radius':n['radius'],'native_tooltip':n['native_ignite_dps_field'],'model_active':m['active'],'model_capacity':m['one'],'model_duration':m['duration'],'model_radius':m['radius'],'model_tooltip':m['native_ignite_dps_field'],'native_life':d['life'],'native_ehp':d['ehp'],'native_regen':d['regen'],'native_spirit':d['free']}
    for k,v in vs.items(): assert math.isclose(float(b[k]),v,rel_tol=1e-7,abs_tol=1e-7),(key,k,b[k],v)
    rows.append(dict(engine=e,id=id,target=target,scenario_enemy=x['scenario_enemy'],native_active=n['active'],model_active=m['active'],model_duration=m['duration'],model_radius=m['radius'],model_capacity=m['one'],native_life=d['life'],native_ehp=d['ehp'],native_free_spirit=d['free'],native_regen=d['regen'],matched_fields=len(vs)))
assert len(rows)==len(ref)==len({(x['engine'],x['id'],x['target']) for x in rows})==120
with (R/'All_Radiance_Paired_Independent.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(f'{len(rows)} paired scenario×engine comparisons, 14 numeric fields per row; 30 distinct candidate XMLs at ten character stages; native/model only.')
