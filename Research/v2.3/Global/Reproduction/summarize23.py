import json,hashlib,csv,gzip,tarfile,shutil,sys,zlib,base64,itertools,re
from pathlib import Path as P
import xml.etree.ElementTree as E
R=P(__file__).resolve().parent; out=R/'out'; p=R.parent/'previous'
def loadlines(name,mark):
 return [json.loads(l.split('\t',1)[1]) for l in (name if isinstance(name,P) else R/name).read_text().splitlines() if l.startswith(mark+'\t')]
def digest(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def write(name,data):
 keys=list(dict.fromkeys(k for r in data for k in r))
 f=(out/name).open('w',newline='',encoding='utf-8-sig');a=csv.DictWriter(f,keys);a.writeheader();a.writerows(data);f.close()
m={r['id']:r for i in (1,2,3,4) for r in json.loads((R/f'manifest{i}.json').read_text())}
rows={};sources={}
for f in ['wave1.log','wave2.log','wave3.log','wave4.log','zzz_correct3.log']:
 for q in loadlines(f,'MODEL_JSON'):
  k=P(q['path']).stem; rows[k]=q;sources[k]=f
if len(rows)!=len(m):raise ValueError(('missing',set(m)-set(rows)))
D=[];cad=[]
for k in sorted(rows):
 q=rows[k];n=q['native'];a=q['corrected'];s=n['stats'];c=a['stats'];x=E.parse(R/'xml'/(k+'.xml'));sha=digest(R/'xml'/(k+'.xml'));assert sha==m[k]['sha256']
 expected={g.get('nameSpec')for g in x.findall('Skills/SkillSet/Skill')[0].findall('Gem')[1:] if g.get('enabled')!='false'}
 issues=[]
 if not expected.issubset(n['applied']):issues.append('incompatible support')
 if any(s[t]<s['Req'+t] for t in ('Dex','Int','Str')):issues.append('attributes')
 if s['SpiritUnreserved']<0:issues.append('spirit')
 if n['disconnected'] or (n['points'],n['asc'])!=(123,8):issues.append('tree')
 if any(not v['enabled']for v in n['jewels'].values()):issues.append('jewel limit')
 actual=min(s[t+'Resist']for t in ['Fire','Cold','Lightning','Chaos'])
 d=dict(id=k,xml_sha256=sha,build_gate='PASS' if not issues else ';'.join(issues),resist75_gate=actual>=75,full_caps=all(s[t+'Resist']==90 for t in ('Fire','Cold','Lightning')) and s['ChaosResist']==75,conditions='neutral 83 Pinnacle; no curses, Wither, Blind, Ground, hits or recent actions',raw_log=sources[k],gear_label=json.dumps({key:val for key,val in m[k].items()if key not in ['id','sha256']},sort_keys=True),native_tooltip=s['IgniteDPS'],native_active=n['activeDPS'],light_corrected_active=a['activeDPS'],native_radius=s['AreaOfEffectRadiusMetres'],corrected_radius=c['AreaOfEffectRadiusMetres'],duration=c['IgniteDuration'],full_ignite=a['activeDPS']*c['IgniteDuration'],Light_inc_percent=n['lightInc'],Radiance_level=n['skillLevel'],points=n['points'],asc=n['asc'],EHP=s['TotalEHP'],phys_dry=s['PhysicalMaximumHitTakenDry'],fire_dry=s['FireDry'],cold_dry=s['ColdDry'],lightning_dry=s['LightningDry'],chaos_dry=s['ChaosDry'],regen=s['LifeRegenRecovery'],life=s['Life'],mana=s['Mana'],ES=s['EnergyShield'],ward=s['Ward'],block=s['BlockChance'],move_mult=s['EffectiveMovementSpeedMod'],free_spirit=s['SpiritUnreserved'],STR=s['Str'],DEX=s['Dex'],INT=s['Int'],reqSTR=s['ReqStr'],reqDEX=s['ReqDex'],reqINT=s['ReqInt'],actions_after_setup=0,budget='unknown joint gear cost')
 for t in ['Fire','Cold','Lightning','Chaos']:
  for sfx in ['Resist','ResistOverCap','ResistTotal']:d[t+sfx]=s.get(t+sfx)
 for dt in [.25,.5,1,2,3,4,6,8]:
  up=min(1,d['duration']/dt);d['avg_success_'+str(dt)]=up*d['light_corrected_active']
 D.append(d)
write('All_Experiments.csv',D); canon={};valid=[]
for d in D:
 if d['xml_sha256'] not in canon and d['build_gate']=='PASS' and d['resist75_gate']:valid.append(d)
 canon[d['xml_sha256']]=d['id']
criteria=['light_corrected_active','avg_success_6','corrected_radius','phys_dry','EHP','regen','move_mult']
vs=[r for r in valid if r['full_caps']]
def dominates(a,b):return all(a[k]>=b[k] for k in criteria) and any(a[k]>b[k] for k in criteria)
PARE=[r for r in vs if not any(dominates(other,r)for other in vs)]
write('Pareto_FullCap.csv',PARE)
qf=out/'Engine'; std=loadlines(qf/'Stable_reopen.log','MODEL_JSON')+loadlines(qf/'Stable_T.log','MODEL_JSON'); dev=loadlines(qf/'Dev_reopen.log','MODEL_JSON')+loadlines(qf/'Dev_T.log','MODEL_JSON')
std={P(r['path']).stem:r for r in std};dev={P(r['path']).stem:r for r in dev};checks={r['id']:r for path in [qf/'SaveDB_Dry_Resources.log',qf/'SaveDB_Dry_T.log'] for r in loadlines(path,'CHECK')};assert std.keys()==dev.keys()==checks.keys()
final=[]
for k,q in sorted(checks.items()):
 st=std[k]['native'];de=dev[k]['native'];a=std[k]['corrected'];d=dict(next(r for r in D if r['id']==k));dr=dev[k]['corrected'];assert st['activeDPS']==de['activeDPS'] and a['activeDPS']==dr['activeDPS'] and abs(q['active']/st['activeDPS'])-1<1e-9;assert d['xml_sha256']==digest(out/'Finalists'/(k+'.xml'));assert d['build_gate']=='PASS' and d['resist75_gate'] and not q['invalid'] and q['points']==123 and q['asc']==8
 assert (d['native_active'],d['light_corrected_active'])==(st['activeDPS'],a['activeDPS']),(k,d['native_active'],st['activeDPS'])
 d.update(Stable_native_active=st['activeDPS'],Dev_native_active=de['activeDPS'],stable_corrected=a['activeDPS'],dev_corrected=dr['activeDPS'],native_after_SaveDB_reopen=q['active'],save_size=q['saveBytes'],runes_checked=q['runeAuditCount'],active_tabula_rare_jewels=q['tabulaSlots'],invalid_runes=q['invalid'])
 for rs,v in q['pools'].items():
  for el,val in v.items():d[rs+'_'+el]=val
 final.append(d)
 z=(out/'Finalists'/(k+'.xml')).read_bytes();(out/'Finalists'/(k+'.pob.txt')).write_bytes(base64.urlsafe_b64encode(zlib.compress(z,9)))
write('Finalists_Stable_Dev_Exhaustion.csv',final)
# Feasible envelope: no fabricated economic orders, same fixed prerequisites; compare only with the most damaging qualifying base row.
stairs=[]
for filters in ['unrestricted_area','wide_long_regen','wide_long_45k_150regen']:
 rr=[r for r in vs if filters=='unrestricted_area' or (r['corrected_radius']>=3.7 and r['duration']>=5 and r['regen']>=150 and (filters!='wide_long_45k_150regen' or r['EHP']>=45000))]
 b=max(rr,key=lambda r:r['light_corrected_active'])
 for x in [0,9000,10000,12500,15000,17500]:
  zz=[r for r in rr if r['phys_dry']>=x];f=max(zz,key=lambda r:r['light_corrected_active']) if zz else {}
  stairs.append(dict(filter=filters,threshold=x,base_id=b['id'],id=f.get('id','none'),active=f.get('light_corrected_active'),lost_vs_filter_baseline_abs=(b['light_corrected_active']-f['light_corrected_active'])if f else '',lost_pct=(1-f['light_corrected_active']/b['light_corrected_active'])*100 if f else '',radius=f.get('corrected_radius'),duration=f.get('duration'),EHP=f.get('EHP'),dry_phys=f.get('phys_dry'),regen=f.get('regen')))
write('Physical_Target_Cost.csv',stairs)
counts=dict(total_measured=len(rows),unique_xml_sha=len(canon),unique_valid=len(valid),fullcap_valid_count=len(vs),all_fullcap_pareto=len(PARE),criteria=criteria,new_distinct_files_vs_all_prior_disk=len(set(canon)-{digest(f) for f in p.rglob('*.xml')}),fresh_finalists=len(checks),stable_tag='v0.27.0',stable_git=json.loads((R/'download/stable_ref.json').read_text())['object']['sha'],dev_git=json.loads((R/'download/dev.json').read_text())['sha'])
(out/'Counts.json').write_text(json.dumps(counts,indent=2));print(counts)
for y in ['search23.py','wave2.py','wave3.py','wave4.py','treeradii.lua','ident_qa.lua','summarize23.py']:shutil.copy2(R/y,out/'Reproduction'/y)
for y in ['dev.json','stable_ref.json','latest.json']:shutil.copy2(R/'download'/y,out/'Engine'/y)
shutil.copy2(R/'tools/pob.py',out/'Reproduction/pob.py');shutil.copy2(p/'Research/v2.2/Gear/bench.lua',out/'Reproduction/bench.lua')
for y in ['manifest1.json','manifest2.json','manifest3.json','manifest4.json']:shutil.copy2(R/y,out/'Reproduction'/y)
with tarfile.open(out/'Reproduction/ExactXML_and_Logs.tar.xz','w:xz',preset=2) as t:
 for y in ['xml','wave1.log','wave2.log','wave3.log','wave4.log','zzz_correct3.log','radii.log','initial.log']:t.add(R/y,arcname=y)
