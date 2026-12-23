#!/usr/bin/env python3
from pathlib import Path
import csv,json,sys
p=Path(sys.argv[1]);V=p/'Verification'
def native(fn):
 result={}
 for s in fn.read_text().splitlines():
  if not s.startswith('MODEL_JSON\t'):continue
  x=json.loads(s.split('\t',1)[1]);name=Path(x.get('file',x.get('path'))).stem;result[name]=x
 return result
rows=[]
for source in ('Finalists_Standalone','Finalists_Late','Finalist_T018','Curse_Final','Curse_Capped','Curse_Ramp'):
 sd=native(V/(source+'_Stable.log')); dd=native(V/(source+'_Dev.log'))
 assert set(sd)==set(dd) and sd,(source,len(sd),len(dd))
 for name,s in sd.items():
  d=dd[name];a,b,c=s['native'],d['native'],s['corrected'];x=a['stats'];y=b['stats'];z=c['stats']
  assert a['skill']=='RadiancePlayer' and a.get('itemSlot')=='Helmet' and a['level']==100
  for valA,valB in [(a['activeDPS'],b['activeDPS']),(c['activeDPS'],d['corrected']['activeDPS']),(x['Life'],y['Life']),(x['TotalEHP'],y['TotalEHP'])]:assert abs(valA-valB)<.00002,(source,name,valA,valB)
  assert all(x[k]>=x['Req'+k] for k in ('Str','Dex','Int')) and x['SpiritUnreserved']>=0,name
  assert a['points']==123 and a['asc']==8 and not a['disconnected'],(source,name,a['points'],a['asc'])
  group='neutral' if source.startswith('Finalist') else 'conditional curse/Wither'
  if name=='PeakCurse_S07_L20_1':name=('T006' if source=='Curse_Capped' else 'R067')+'_L20_Heightened_10Wither'
  dur=z['IgniteDuration'];act=c['activeDPS']
  rows.append(dict(id=name,scenario=group,native_stable=a['activeDPS'],native_dev=b['activeDPS'],native_tooltip=x['IgniteDPS'],corrected_active=act,one_ignite=act*dur,duration=dur,native_radius=x['AreaOfEffectRadiusMetres'],radius=z['AreaOfEffectRadiusMetres'],ehp=x['TotalEHP'],dry_phys=x['PhysicalMaximumHitTakenDry'],dry_fire=x['FireDry'],dry_cold=x['ColdDry'],dry_light=x['LightningDry'],dry_chaos=x['ChaosDry'],life=x['Life'],regen=x['LifeRegenRecovery'],move=x['EffectiveMovementSpeedMod'],life_fire=x['FireResist'],life_cold=x['ColdResist'],life_light=x['LightningResist'],life_chaos=x['ChaosResist'],over_fire=x['FireResistOverCap'],over_cold=x['ColdResistOverCap'],over_light=x['LightningResistOverCap'],over_chaos=x['ChaosResistOverCap'],spirit=x['SpiritUnreserved'],str=x['Str'],reqStr=x['ReqStr'],dex=x['Dex'],reqDex=x['ReqDex'],int=x['Int'],reqInt=x['ReqInt'],points=a['points'],asc=a['asc'],applied=' / '.join(a['applied']),evidence='Stable v0.27.0 and Dev fe64d19 exact source; Light and cadence model; no live'))
with (p/'Finalists.csv').open('w',newline='') as g:
 w=csv.DictWriter(g,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
with (p/'Finalist_Cadence_Inputs.csv').open('w',newline='') as g:
 w=csv.writer(g);w.writerow(['id','evidence','active','duration','radius'])
 for r in rows:w.writerow([r['id'],r['scenario'],r['corrected_active'],r['duration'],r['radius']])
 for s in [
  ('H019','v2.0',230303.50798,4.37614678899,3.7),
  ('E0027','v2.1',290036.038968,5.529850746269,3.7),
  ('AncientAegis','v2.2',290036.038968,5.529850746269,3.7),
  ('WideLong','v2.2',620653.101354,4.927685950413,3.7),
  ('Y001','v2.2',787624.489665,2.67086330935,3.7),
  ('Y005','v2.2',1023913.405944,2.67086330935,2.4),
  ('Y017','v2.2',1159082,2.67086330935,2.4),
  ('Y021','v2.2 seasonal',1175759.56,2.63298,2.4)
 ]: w.writerow(s)
print(len(rows),'finalist and sensitivity build states independently replayed in both engines')
