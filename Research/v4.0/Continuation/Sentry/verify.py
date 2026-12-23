import json,math
from pathlib import Path
p=Path(__file__).resolve().parent
def read(e):
 rows=[json.loads(i[7:]) for i in (p/f'{e}.log').read_text().splitlines() if i.startswith('SENTRY ')]
 assert len(rows)==4
 return {r['id']:r for r in rows}
s=read('stable');d=read('dev');assert s==d
for stage in ('campaign','lab'):
 c=s[stage+'_control'];v=s[stage+'_sentry'];ss=v['results']
 for rec in v,c:
  assert rec['spirit_free']>=0 and all(a>=x for a,x in zip(rec['attributes'],rec['req']))
  assert rec['warcry_level']==5
 for fld in ('engineConditional','externalLightPlusExplicitCount'):
  cap=ss[0][fld]['capacity']
  for x in ss:assert math.isclose(cap,x[fld]['capacity'],rel_tol=1e-11) and math.isclose(cap,x[fld]['rate']*x[fld]['duration'],rel_tol=1e-11)
  top=c['results'][0][fld]['rate']; print(stage,fld,'first measured higher',next((x['N'] for x in ss if x[fld]['rate']>=top),None))
 for rec in (c,v):
  print(rec['id'],rec['base'],rec['results'][0]['externalLightPlusExplicitCount'],rec['results'][-1]['externalLightPlusExplicitCount'],rec['ehp'],rec['dry']['Physical'],rec['regen'],rec['res'])
 print([(x['N'],round(x['externalLightPlusExplicitCount']['rate'],1)) for x in ss])
(p/'DUAL_ENGINE.json').write_text(json.dumps({'same_all_exported_fields':True,'stable':'fe64d19f40608af7595d4a737441c7651aa33e2f','dev':'e18d730c3521b3845ae0e251cbc07a4b3c8db9c7','results':s},ensure_ascii=False,indent=2))
