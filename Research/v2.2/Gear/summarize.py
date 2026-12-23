from pathlib import Path as P
import xml.etree.ElementTree as E, csv,json,hashlib,math,tarfile,os,glob,gzip,shutil,collections
w=P(__file__).resolve().parent;root=w.parent;D=w/'Delivery';D.mkdir(exist_ok=True)
masters={}
for fn in ['cases','phase2','phase3','phase4','phase5','phase6','phase7']:
 for q in json.loads((w/(fn+'.json')).read_text()):
  if isinstance(q,list):q=dict(id=q[0],base=q[1],ringMode=q[2])
  masters[q['id']]=q
def csvout(name,rows):
 if not rows:return
 cols=list(dict.fromkeys(k for r in rows for k in r));f=(D/name).open('w',newline='',encoding='utf-8-sig');wr=csv.DictWriter(f,cols);wr.writeheader();wr.writerows(rows);f.close()
def packcsv(name,rows):
 f=gzip.open(D/name,'wt',newline='',encoding='utf-8-sig');cols=list(dict.fromkeys(k for r in rows for k in r));wr=csv.DictWriter(f,cols);wr.writeheader();wr.writerows(rows);f.close()
allr=[];hist=[];stk=[]
xdirs={}
for p in sorted((w/'logs').glob('*.log')):
 for l in p.open():
  if not l.startswith('MODEL_JSON\t'):continue
  try:q=json.loads(l.split('\t')[1])
  except:continue
  id=P(q['path']).stem
  if id not in masters:continue
  m=masters[id];x=xdirs.setdefault(id,E.parse(w/'xml'/(id+'.xml')).getroot());n=q['native'];a=q['corrected'];s=n['stats'];v=a['stats'];effects=[g.get('nameSpec') for g in x.find('Skills/SkillSet/Skill').findall('Gem')[1:] if g.get('enabled')!='false'];miss=list(set(effects)-set(n['applied']));er=sorted(t for t in ['Dex','Str','Int'] if s[t]<s['Req'+t]);re=[e+'<75' for e in ('Fire','Cold','Lightning','Chaos') if s[e+'Resist']<75];earn=1 if m.get('mode','').startswith('reward-') else 0
  if n['points']!=123+earn or n['asc']!=8:er+=['points']
  if miss:er+=['support:'+','.join(miss)]
  if s['SpiritUnreserved']<0:er+=['Spirit']
  if n['disconnected']:er+=['tree']
  if any(not z['enabled'] for z in n['jewels'].values()):er+=['jewel_limit']
  if sum('Legacy of' in (i.text or '')for i in x.findall('Items/Item') if 'Rune: Legacy of' in (i.text or ''))>1:er+=['legacy_pair'] # all standalone items at this point are allocated/equipped or rare jewels; only rune counting.
  er+=re;d=a['activeDPS'];du=v['IgniteDuration'];rad=v['AreaOfEffectRadiusMetres'];k=str(p.name)
  out=dict(id=id,engine=('v0.26.0' if k.startswith('pinStable')else 'ba27320' if k.startswith('pinDev')else 'v0.27.0-fe64d19f'),scenario=q['scenario'],valid=not er,reject=';'.join(er),points=n['points'],asc=n['asc'],league_reward_needed=bool(earn),level=n['level'],enemy_level=n['enemyLevel'],skill=n['skill'],skill_level=n['skillLevel'],light=n['lightInc'],native_tooltip=s['IgniteDPS'],native_active=n['activeDPS'],calibrated_active=d,per_ignite=d*du,seconds=du,radius_m=rad,renew4=d*min(1,du/4),renew6=d*min(1,du/6),renew8=d*min(1,du/8),straight_contact_5m_s=2*rad/5,EHP=s['TotalEHP'],life=s['Life'],regen=s['LifeRegenRecovery'],phys_dry=s['PhysicalMaximumHitTakenDry'],fire_dry=s['FireDry'],cold_dry=s['ColdDry'],lightning_dry=s['LightningDry'],chaos_dry=s['ChaosDry'],armour=s['Armour'],es=s.get('EnergyShield'),ward=s['Ward'],native_ward_cost=s.get('WardCost',0),mana_cost=s.get('ManaCost',0),block=s['BlockChance'],movement_mult=s['EffectiveMovementSpeedMod'],freeSpirit=s['SpiritUnreserved'],STR=s['Str'],reqSTR=s['ReqStr'],DEX=s['Dex'],reqDEX=s['ReqDex'],INT=s['Int'],reqINT=s['ReqInt'],jewels=len(n['jewels']),passive_aura=any(g.get('enabled')=='true' and g.find("Gem[@nameSpec='Withering Presence']") is not None for g in x.findall('Skills/SkillSet/Skill')),unmeasured_other_dps='not added',source_log=k,xml_sha=hashlib.sha256((w/'xml'/(id+'.xml')).read_bytes()).hexdigest())
  for e in ('Fire','Cold','Lightning','Chaos'):
   for st,key in [('Resist','res'),('ResistTotal','uncapped'),('ResistOverCap','overcap')]:out[key+'_'+e]=s.get(e+st)
  if k.startswith('pin'):hist.append(out)
  elif k.startswith(('stack','peakstack')):stk.append(out)
  else:allr.append(out)
allr=sorted({r['id']:r for r in allr}.values(),key=lambda r:r['id']);valid=[r for r in allr if r['valid']]
packcsv('All_Current_Rows.csv.gz',allr);csvout('Pinned_Comparison.csv',hist);csvout('Withering_Presence_Native.csv',stk)
field=['calibrated_active','per_ignite','phys_dry','fire_dry','chaos_dry','radius_m','regen','EHP'];g=lambda r:[r[x]for x in field]
front=[r for r in valid if not any(all(a>=b for a,b in zip(g(t),g(r))) and any(a>b for a,b in zip(g(t),g(r))) for t in valid if t is not r)];csvout('Pareto.csv',front)
keeper=['J0000','L0000','L0036','N0002','N0006','N0012','N0066','N0068','U002','U010','U011','U014','U015','TN0066-obs60','TN0067-perf60','W000','W014','W016','W020','W021','W023','W027','W035','W037','W041','W002','W030','W033','W034','W046','W053']+[k for k in masters if k.startswith('Y')]
csvout('Selected_Current.csv',[r for r in allr if r['id']in keeper])
for id in keeper:
 f=w/'xml'/(id+'.xml')
 if f.exists():(D/'Finalists').mkdir(exist_ok=True);shutil.copyfile(f,D/'Finalists'/f.name)
# Compute finite exposure to Wither, keeping damage uptime and interval conditional.
ramp=[];calib=collections.defaultdict(dict)
for r in stk:
 if not r['valid']:continue
 i=0 if r['scenario']=='pinnacle' else int(r['scenario'].split('-s')[-1]);calib[r['id']][i]=r
for id,x in calib.items():
 if 10 not in x or 0 not in x:continue
 for sec in (1,2,4,6,8,12,15.6,20,30,60):
  span=1.56 # normal-quality unaltered L13, 1560ms in act_int.lua; before first pulse = conservative fresh phase.
  steps=sorted({0,sec}|{i*span for i in range(1,11) if i*span<=sec});area=0
  for a,b in zip(steps,steps[1:]):
   i=min(int((a+0.000001)/span),10)
   area+=(b-a)*(x[0]['calibrated_active']+(x[10]['calibrated_active']-x[0]['calibrated_active'])*i/10)
  ramp.append(dict(id=id,contact_s=sec,pulse_s=span,peak_stacks=min(10,int((sec+.000001)/span)),mean_active_while_ignited=area/sec,mean_active_at_75pct_uniform_ignite=area/sec*.75,optimistic_interval_average_note='no disengage; fresh phase 1.56s till first pulse; all branches require aura+Ignite to retain >3 base-duration stacks, assumed linear verified 1/3/5/7/10'))
csvout('Wither_Contact_Ramp.csv',ramp)
(D/'Counts.json').write_text(json.dumps(dict(measured=len(allr),generated=len(masters),unique_xml_sha=len({r['xml_sha']for r in allr}),passed=len(valid),pareto=len(front),rejects=collections.Counter(r['reject']for r in allr if not r['valid']),pinned=len(hist),stack_rows=len(stk)),indent=2))
for file in ['create.py','phase2.py','phase3.py','finalcross.py','peak.py','finishgraph.py','followgraph.py','affidx.py','bench.lua','runbatch.sh','summarize.py']:
 shutil.copyfile(w/file,D/file)
with tarfile.open(D/'Exact_Inputs_Raw_Logs.tar.xz','w:xz',preset=2)as t:
 for d in ['xml','logs']:
  t.add(w/d,arcname=d)
 for p in [w/'cases.json',*sorted(w.glob('phase*.json'))]:t.add(p,arcname=p.name)
print((D/'Counts.json').read_text())
