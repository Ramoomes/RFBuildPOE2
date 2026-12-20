import csv,json,math,sys
from pathlib import Path
P=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/kitava-v22')
R=P/'root'
def records(p,tag):
 for l in p.read_text().splitlines():
  if l.startswith(tag+'\t'):yield json.loads(l.split('\t',1)[1])
def wr(p,values):
 if not values:return
 columns=list(dict.fromkeys(k for r in values for k in r))
 with p.open('w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=columns);w.writeheader();w.writerows(values)
def endgame(ps):
 for f in ps:
  for l in records(f,'MODEL_JSON'):
   for k in ('native','corrected'):
    x=l.get(k)
    if not x:continue
    a=x['stats']; rate=x.get('activeDPS') or 0; duration=a.get('IgniteDuration',0); 
    assert x['skill']=='RadiancePlayer'
    row=dict(file=Path(l['path']).stem,engine=f.stem.removeprefix('Multi_'),layer=k,scenario=l['scenario'],
     skill=x['skillLevel'],active=rate,pobDisplayed=a.get('IgniteDPS'),oneSuccessfulIgnite=rate*duration,
     duration=duration,radius=a.get('AreaOfEffectRadiusMetres'),usesEternal='Eternal Flame II' in x['applied'],
     ehp=a.get('TotalEHP'),dryPhys=a.get('PhysicalMaximumHitTakenDry'),dryFire=a.get('FireMaximumHitTakenDry'),dryCold=a.get('ColdMaximumHitTakenDry'),
     dryLight=a.get('LightningMaximumHitTakenDry'),dryChaos=a.get('ChaosMaximumHitTakenDry'),ward=a.get('Ward'),wardCost=a.get('WardCost'),
     armour=a.get('Armour'),regen=a.get('LifeRegenRecovery'),move=a.get('EffectiveMovementSpeedMod'),str=a.get('Str'),dex=a.get('Dex'),int=a.get('Int'),
     freeSpirit=a.get('SpiritUnreserved'),legalAttrs=all(a.get(q,0)>=a.get('Req'+q,0) for q in ('Str','Dex','Int')),
     underBudgetPoints=x['points']<=123 and x['asc']<=8,applied='|'.join(x['applied']))
    for t in ('Fire','Cold','Lightning','Chaos'):
     for s in ('Resist','ResistMax','ResistTotal','ResistOverCap'):row[t+s]=a.get(t+s)
    for step in (2,3,4,6,8):
     row[f'mean_if_guaranteed_success_{step}s']=rate*min(duration/step,1)
    yield row
p=R/'Engine';wr(p/'Native_Comparison.csv',list(endgame(sorted(p.glob('Multi_*.log')))));wr(p/'Blood_Comparison.csv',list(endgame([p/'Blood_Native.log'])))
campaign=[]
for f in sorted((R/'Guide').glob('Campaign*.log')):
 for r in records(f,'SPRINT_JSON'):
  for group,raw in sorted(r['groups'].items()):
   mode,skill=group.split(':',1)
   for key in (['native','lightModel'] if 'corrected' in raw else ['native']):
    x=raw.get('corrected',{}) if key=='lightModel' else raw;a=x['stats']; duration=a.get('IgniteDuration',0); rate=x.get('activeDPS') or 0
    z=dict(engine=f.stem,level=r['level'],variant=Path(r['path']).stem,condition=mode,skill=skill,layer=key,
     activeIgnite=rate,duration=duration,oneIg=duration*rate,periodic6s=rate*min(duration/6,1),radius=a.get('AreaOfEffectRadiusMetres'),directHit=a.get('AverageHit'),
     ehp=a.get('TotalEHP'),phys=a.get('PhysicalMaximumHitTaken'),life=a.get('Life'),fire=a.get('FireResist'),cold=a.get('ColdResist'),light=a.get('LightningResist'),chaos=a.get('ChaosResist'),
     spirit=a.get('SpiritUnreserved'),armour=a.get('Armour'),regen=a.get('LifeRegenRecovery'),legalAttributes=all(a.get(q,0)>=a.get('Req'+q,0) for q in ('Str','Dex','Int')),
     supports='|'.join(x['applied']))
    campaign.append(z)
wr(R/'Guide'/'Native_Campaign.csv',campaign)
