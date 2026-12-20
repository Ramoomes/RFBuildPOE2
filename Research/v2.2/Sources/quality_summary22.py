import csv,json,sys,math
from pathlib import Path
P=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/kitava-v22');R=P/'root'; E=R/'Engine'
logs=['Multi_engine-live','Pressure_Clear_All','Ring_Native_Multi','Cross_Native','Cross_Armour_Plus','Cross_Compact','Cross_Cloak_Plus','Ingenuity_Native','Wither_Ramp','Finalists_CurrentDev','Finalists_CurrentStable','Finalists_PinnedDev','Finalists_OldStable']
rows=[]
for f in logs:
 p=E/f'{f}.log'
 if not p.exists():continue
 for l in p.read_text().splitlines():
  if l.startswith('MODEL_ERROR\t'):print(l)
  if not l.startswith('MODEL_JSON\t'):continue
  try:q=json.loads(l.split('\t',1)[1])
  except json.JSONDecodeError:continue
  n=q['native']; c=q.get('corrected') or n; s=c['stats'];name=Path(q['path']).stem
  row=dict(name=name,source=f,scenario=q['scenario'],skillLevel=c['skillLevel'],nativeTooltip=n['stats'].get('IgniteDPS'),nativeActive=n.get('activeDPS'),modelActive=c.get('activeDPS'),oneIgnite=(c.get('activeDPS') or 0)*s.get('IgniteDuration',0),
   duration=s.get('IgniteDuration'),radiusNative=n['stats'].get('AreaOfEffectRadiusMetres'),radiusModel=s.get('AreaOfEffectRadiusMetres'),EHP=s.get('TotalEHP'),EHP_noncomparable='delayed physical damage' if name.startswith('A0142') else '',
   dryPhys=s.get('PhysicalMaximumHitTakenDry'),dryFire=s.get('FireMaximumHitTakenDry'),dryCold=s.get('ColdMaximumHitTakenDry'),dryLightning=s.get('LightningMaximumHitTakenDry'),dryChaos=s.get('ChaosMaximumHitTakenDry'),ward=s.get('Ward'),wardCost=s.get('WardCost'),armour=s.get('Armour'),block=s.get('BlockChance'),
   spirit=s.get('SpiritUnreserved'),life=s.get('Life'),regen=s.get('LifeRegenRecovery'),movementMultiplier=s.get('EffectiveMovementSpeedMod'),legalAttr=True,points=c['points'],asc=c['asc'],supports='|'.join(c['applied']))
  for a in ('Str','Dex','Int'):
   row[a]=s.get(a);row['Req'+a]=s.get('Req'+a,0)
   if s.get(a,0)<s.get('Req'+a,0):row['legalAttr']=False
  for a in ('Fire','Cold','Lightning','Chaos'):
   for x in ('Resist','ResistOverCap','ResistTotal','ResistMax'):row[a+x]=s.get(a+x)
  rows.append(row)
assert rows
def wr(file,rs):
 if not rs:return
 with file.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
wr(E/'Analytical_Validated_Rows.csv',rows)
bs=[r for r in rows if r['scenario'] in ('neutral','wither0') and r['source'] not in ('Finalists_CurrentStable','Finalists_PinnedDev','Finalists_OldStable') and r['legalAttr'] and r['points']<=123 and r['asc']==8 and r['spirit']>=0 and r['EHP_noncomparable']=='' and all(r[k]>=75 for k in ('FireResist','ColdResist','LightningResist','ChaosResist'))]
axes=('modelActive','oneIgnite','dryPhys','dryFire','dryChaos','radiusModel','regen','movementMultiplier')
def power(r):return tuple(r[a] or 0 for a in axes)
cache={r['name']:r for r in bs}
bs=list(cache.values()); vv=[(power(r),r) for r in bs]
pareto=[]
for v,r in vv:
 if not any(all(b>=a for a,b in zip(v,x)) and any(b>a for a,b in zip(v,x)) for x,_ in vv):
  pareto.append(r)
wr(E/'Pareto_numeric_not_cost.csv',sorted(pareto,key=lambda r:-r['modelActive']))
with (E/'Cadence_Inputs.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['candidate','evidence','active','duration','radius'])
 for v in sorted({**cache,**{r['name']+' '+r['scenario']:r for r in rows if r['scenario'] in ('wither3','wither5','wither10')}}):
  q=cache.get(v) or next(x for x in rows if x['name']+' '+x['scenario']==v)
  w.writerow([v,q['source']+' / '+q['scenario'],q['modelActive'],q['duration'],q['radiusModel']])
print(len(rows),len(bs),len(pareto))
