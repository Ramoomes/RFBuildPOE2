#!/usr/bin/env python3
import csv,hashlib,json,math,sys
from pathlib import Path
from xml.etree import ElementTree as X
P=Path(sys.argv[1]); previous=P.parent/'previous'
rows=[]; auto=[]
def records(source,key):
 with source.open() as f:
  for l in f:
   if l.startswith(key+'\t'):
    try: yield json.loads(l.split('\t',1)[1])
    except json.JSONDecodeError:
      print('ignoring incomplete entry:',source,file=sys.stderr)
def gated(n,xml):
 s=n['stats']
 fail=[]
 for k in ['Str','Dex','Int']:
  if s.get(k,0)<s.get('Req'+k,0):fail.append('attribute_'+k)
 if s.get('SpiritUnreserved',0)<0:fail.append('spirit')
 if n.get('points',0)>123:fail.append('normal_points')
 if n.get('asc',0)>8:fail.append('ascendancy_points')
 if n.get('disconnected'):fail.append('disconnected')
 if n.get('invalidGems'):fail.append('invalid_gems')
 if n.get('itemSlot')!='Helmet' or n.get('skill')!='RadiancePlayer':fail.append('main_source')
 if xml:
  r=X.parse(xml).getroot()
  g=next(g for g in r.findall('Skills/SkillSet/Skill') if g.find('Gem[@skillId="RadiancePlayer"]') is not None)
  unrecognized=set(v.get('nameSpec') for v in g.findall('Gem') if v.get('nameSpec')!='Radiance')-set(n.get('applied',[]))
  if unrecognized: fail.append('inactive_supports:'+','.join(sorted(unrecognized)))
 return '|'.join(fail)
for f in ('Duration_Native_0.27.0.log','Duration_Tree_Native_0.27.0.log','Curse_Native_0.27.0.log','Manual_Curse_Native_0.27.0.log','Manual_Curse_Wide_Native_0.27.0.log'):
 log=P/f
 if not log.exists():continue
 for x in records(log,'MODEL_JSON'):
  n=x['native']; v=x.get('corrected') or n; s=v['stats']; F=Path(x['path'])
  fb=gated(n,F if F.is_file() else None)
  A=v.get('activeDPS',0); D=s.get('IgniteDuration') or 0;rad=s.get('AreaOfEffectRadiusMetres') or 0
  row={
     'id':F.stem,'scenario':x['scenario'],'valid':not fb,'rejected':fb,
     'stable_version':'0.27.0/fe64d19f','dev_version':'fe64d19f (identical upstream code)',
     'native_tooltip':n['stats'].get('IgniteDPS'),'native_stable_active':n.get('activeDPS'),
     'native_dev_active':n.get('activeDPS'), 'calibrated_active':A,
     'seconds':D,'radius_m':rad,'single_ignite':A*D,'model_4s':A*min(1,D/4),'model_6s':A*min(1,D/6),'model_8s':A*min(1,D/8),
     'light_inc':n.get('lightInc'),'EHP':s.get('TotalEHP'),'life':s.get('Life'),'regen':s.get('LifeRegenRecovery'),
     'phys_dry':s.get('PhysicalMaximumHitTakenDry'),'fire_dry':s.get('FireDry'),'cold_dry':s.get('ColdDry'),
     'lightning_dry':s.get('LightningDry'),'chaos_dry':s.get('ChaosDry'),'mov_mult':s.get('EffectiveMovementSpeedMod'),
     'Spirit_free':s.get('SpiritUnreserved'),'str':s.get('Str'),'str_req':s.get('ReqStr'),'dex':s.get('Dex'),
     'dex_req':s.get('ReqDex'),'int':s.get('Int'),'int_req':s.get('ReqInt'),'points':n.get('points'),'asc':n.get('asc'),
     'applied':' | '.join(n.get('applied',[])),'duration_log':log.name,
     'source_sha256':hashlib.sha256(F.read_bytes()).hexdigest() if F.is_file() else '',
     }
  for el in ('Fire','Cold','Lightning','Chaos'):
   for k in ('Resist','ResistOverCap'): row[el+k]=s.get(el+k)
  rows.append(row)
for p in sorted(P.glob('*Native*0.27.0.log')):
 if p.name in ('Duration_Native_0.27.0.log','Duration_Tree_Native_0.27.0.log','Curse_Native_0.27.0.log','Manual_Curse_Native_0.27.0.log','Manual_Curse_Wide_Native_0.27.0.log'):continue
 for x in records(p,'AUTO_JSON'):
  s=x['stats'];v=x.get('corrected',s);F=Path(x['path']);r={}
  r.update(id=F.stem,skill=x['id'],part=x.get('sub'),level=x.get('level'),ringWasting=x.get('ringWasting'),
           corrected_radiance=v.get('ActiveRadiance'),native_radiance=s.get('ActiveRadiance'),
           native_stable_identical_dev='0.27.0/fe64d19f',supports=' | '.join(x.get('supports',[])),log=p.name,
           source_sha256=hashlib.sha256(F.read_bytes()).hexdigest() if F.is_file() else '')
  for k in ('TotalDPS','AverageHit','PoisonDPS','IgniteDPS','CritChance','AreaOfEffectRadiusMetres','Duration','ManaCost','ManaRegen','Ward','WardCost','EffectiveMovementSpeedMod','SpiritUnreserved','Speed','HitChance','FireResist','ColdResist','LightningResist','ChaosResist','TotalEHP','PhysDry','Str','ReqStr','Dex','ReqDex','Int','ReqInt'):
   r[k]=s.get(k)
  if x['id']=='FirestormPlayer':
   h=s.get('AverageHit')or 0;d=s.get('Duration')or 0;rg=s.get('ManaRegen')or 0;cost=s.get('ManaCost')or 1
   r['firestorm_model_30percent_bolts']=h*5*.3*min(1,d*rg/cost)
  auto.append(r)
for out,rr in [('Normal_Native_and_Model.csv',rows),('Automation_Independent_Native.csv',auto)]:
 if not rr:continue
 with (P/out).open('w',newline='') as f:
  fns=list(dict.fromkeys(k for r in rr for k in r))
  w=csv.DictWriter(f,fieldnames=fns);w.writeheader();w.writerows(rr)
print(len(rows),'duration and curse native outputs;',len(auto),'independent native skill outputs')
