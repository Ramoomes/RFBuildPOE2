from pathlib import Path
import csv,hashlib,json,io,math,re,tarfile
S=Path('.');O=S/'deliverables'
def csvout(name,head,rows):
 with (O/name).open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f);w.writerow(head);w.writerows(rows)
def log(p,label):
 for l in p.open():
  if l.startswith(label+'\t'):
   try:yield json.loads(l.partition('\t')[2])
   except ValueError:continue
def val(d,k):return d.get(k,'')
gear=[]
for p in sorted(S.glob('Spirit*Gear*Native*.log')):
 for o in log(p,'RESULT'):
  q=o['native'];c=o['corrected'];a=q['Spirit']-q['SpiritUnreserved']
  gear.append([o['name'],q['Spirit'],a,q['SpiritUnreserved'],o['draw'],q.get('TotalEHP'),q.get('PhysicalMaximumHitTaken'),q.get('LifeRegenRecovery'),q.get('ManaRegen'),q.get('RadianceActive'),c.get('RadianceActive'),*(q.get(k) for k in ['FireResist','ColdResist','LightningResist','ChaosResist','Str','ReqStr','Dex','ReqDex','Int','ReqInt'])])
csvout('Spirit_Actual_Gear_A_B.csv',['fixture','spirit','required_reservation','spirit_left','temporary_add_spirit','ehp','phys_max_not_dry','life_regen','mana_regen','native_active','model_active','fire','cold','lightning','chaos','str','req_str','dex','req_dex','int','req_int'],gear)
A=[]
for p in sorted(S.glob('Auto_*Native*.log')):
 for x in log(p,'AUTO_JSON'):
  s=x['stats'];c=x.get('corrected',{})
  a=s.get('IgniteUnmitigatedDamage',0)/s.get('IgniteDuration',1)*s.get('IgniteEffMult',0)
  model=c.get('IgniteUnmitigatedDamage',0)/c.get('IgniteDuration',1)*c.get('IgniteEffMult',0)
  A.append([p.name,Path(x['path']).stem,x['id'],x['level'],' / '.join(x.get('supports',())),val(s,'SpiritUnreserved'),a,model,*(val(s,k) for k in ['IgniteDPS','AverageHit','TotalDPS','PoisonDPS','PoisonDuration','AreaOfEffectRadiusMetres','Duration','TotalEHP','PhysicalMaximumHitTaken','EffectiveMovementSpeedMod','ChaosResist','Int','ReqInt','Dex','ReqDex'])])
csvout('Automatic_Skill_Candidate_AB.csv',['log','fixture','skill','level','applied_supports','spirit_unreserved','native_active_ignite','light_active_only_radiance','native_ignite_tooltip','average_native_hit','native_totaldps','native_poison','poison_duration','radius','skill_duration','ehp','maximum_phys_not_dry','movement_mod','chaos_res','int','req_int','dex','req_dex'],A)

D={z['name']:z for p in S.glob('*Stable.log') if 'Wind' not in p.name and 'Wither' not in p.name and 'Auto_' not in p.name for z in log(p,'RESULT') if z['name'].startswith(('SP_','C'))}
pair=[]
for q in log(S/'Crosscheck_Native_Dev.log','RESULT'):
 z=D.get(q['name'])
 if z:
  sel=['RadianceActive','IgniteDuration','AreaOfEffectRadiusMetres','SpiritUnreserved','LifeRegenRecovery','ManaRegen','TotalEHP','LifeOnKill']
  delta={k:[z['native'].get(k),q['native'].get(k)] for k in sel if z['native'].get(k)!=q['native'].get(k)}
  pair.append([q['name'],len(delta)==0,json.dumps(delta,separators=(',',':'))])
csvout('Stable_Dev_A_B.csv',['fixture','identical_selected_native_fields','deltas'],pair)
paths=[Path(k) for k in ['catalog_stable.log','manifest.json','manifest_gear.json'] if Path(k).is_file()]
paths+=sorted(S.glob('*Native*.log'))
# Include exact input for every measured native result. Negative controls kept inside evidence, not release import.
keepers=set()
for p in paths:
 if p.name.endswith('.log') and p.name!='catalog_stable.log':
  for z in log(p,'RESULT'):keepers.add(S/'fixtures'/(z['name']+'.xml'))
  for z in log(p,'AUTO_JSON'):keepers.add(S/'fixtures'/Path(z['path']).name)
paths+=sorted(k for k in keepers if k.is_file())
with tarfile.open(O/'Native_Evidence_and_Replays.tar.xz','w:xz',preset=6) as tar:
 for p in paths:tar.add(p,arcname=str(p))
summary={'actual_gear_runs':len(gear),'auto_group_observations':len(A),'stable_dev_compared':len(pair),'stable_dev_exact':sum(x[1] for x in pair),'native_inputs_in_evidence':sum(p.suffix=='.xml' for p in paths)}
(O/'Additional_Counts.json').write_text(json.dumps(summary,indent=2)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
(O/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(O.iterdir()) if p.is_file() and p.name!='SHA256SUMS.txt'))
print(summary)
