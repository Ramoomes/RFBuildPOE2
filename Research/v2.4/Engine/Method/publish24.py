"""Assemble evidence, never commits. Input archive requires the frozen v2.3 fixtures."""
from pathlib import Path
import csv,json,hashlib,xml.etree.ElementTree as ET,re,shutil,base64,zlib,tarfile,sys,io
P=Path(sys.argv[1]).resolve();S=P/'Ship';S.mkdir(exist_ok=True)
for k in 'Finalists Automation Method Verification'.split():(S/k).mkdir(exist_ok=True)
F=lambda a:format(a,'.12g') if isinstance(a,float) else a
def save(n,rows):
 if rows:
  with (S/n).open('w',newline='',encoding='utf-8') as h:
   w=csv.DictWriter(h,fieldnames=list(rows[0]));w.writeheader();w.writerows([{k:F(v) for k,v in r.items()} for r in rows])
def lines(f,t):
 if f.exists():
  for l in f.read_text().splitlines():
   if l.startswith(t+'\t'):
    try:yield json.loads(l.split('\t',1)[1])
    except ValueError:continue
md={q['id']:q for f in (P/'Method').glob('wave*.json') for q in json.loads(f.read_text())}
Psrc=Path('/tmp/kitava-v23/primary/xml')
legacy={hashlib.sha256(ET.tostring(ET.parse(f).getroot())).hexdigest() for f in Psrc.glob('*.xml')} if Psrc.is_dir() else set()
shas={};rows=[]
pinned=Path('/tmp/kitava-v23/primary/engine/src/Data/ModRunes.lua')
if not pinned.exists():pinned=Path(sys.argv[2])/'src/Data/ModRunes.lua'
rune_src=pinned.read_text();rune_limits={}
for m in re.finditer(r'^\t\["([^"]+)"\] = \{\n(.*?)(?=^\t\["[^"]+"\] = \{\n|\Z)',rune_src,re.M|re.S):
 z=m[2].split('\n\t\t},')[0];k=re.search(r'\blimit = (\d+)',z);g=re.search(r'\blimitId = "([^"]+)"',z)
 if k:rune_limits[m[1]]=(g[1] if g else m[1],int(k[1]))
def rune_failure(x):
 groups={}
 for sl in x.findall('Items/ItemSet/Slot'):
  i=sl.get('itemId','0')
  if i=='0':continue
  b=x.find(f'Items/Item[@id="{i}"]')
  for v in re.findall(r'^\s*Rune: ([^\n]+?)\s*$',b.text,re.M):
   if v in rune_limits:groups.setdefault(rune_limits[v],[]).append(v)
 return '; '.join('over-limit '+g[0]+': '+', '.join(vs) for g,vs in groups.items() if len(vs)>g[1])

def family(i):
 seen=set()
 while i in md and i not in seen:
  seen.add(i);q=md[i]
  if q.get('flower'):return 'unpriced double-corruption Fireflower +6 Fire/+1 all'
  i=q.get('source') or q.get('src') or ''
 return 'no added +1 all-skills Fireflower'
for f in sorted((P/'Logs').glob('wave*.log')):
 for y in lines(f,'MODEL_JSON'):
  n=y['native'];v=y['corrected'];s=v['stats'];i=Path(y['path']).stem;x=ET.parse(P/'Fixtures'/(i+'.xml'));h=hashlib.sha256(ET.tostring(x.getroot())).hexdigest()
  no=any('Allocates Rock Solid' in (o.text or '') for o in x.findall('Items/Item'))
  rune_bad=rune_failure(x);valid=(not no)and not rune_bad and n['skill']=='RadiancePlayer' and n['itemSlot']=='Helmet' and len(n['applied'])==5 and not n['disconnected'] and n['points']<=123 and n['asc']<=8 and all(s[a]>=s.get('Req'+a,0) for a in ('Str','Dex','Int')) and s['SpiritUnreserved']>=0
  caps=[s[e+'Resist'] for e in ['Fire','Cold','Lightning','Chaos']]; shas.setdefault(h,i)
  row=dict(id=i,xml_sha256=h,first_xml=shas[h],historical_exact=h in legacy,engine='Dev 0.27.0 / fe64d19f',model_gate=valid,cap75=valid and min(caps)>=75,full_caps=valid and min(caps[:3])>=90 and caps[3]>=75,scope=family(i),native_tooltip=n['stats']['IgniteDPS'],native_active=n['activeDPS'],light_active=v['activeDPS'],radius_native=n['stats']['AreaOfEffectRadiusMetres'],radius_model=s['AreaOfEffectRadiusMetres'],duration=s['IgniteDuration'],one_success=v['activeDPS']*s['IgniteDuration'],ehp=s['TotalEHP'],phys_ward0=s['PhysicalMaximumHitTakenDry'],regen=s['LifeRegenRecovery'],move=s['EffectiveMovementSpeedMod'],life=s['Life'],es=s['EnergyShield'],mana=s['Mana'],fire=caps[0],cold=caps[1],lightning=caps[2],chaos=caps[3],STR=s['Str'],DEX=s['Dex'],INT=s['Int'],spirit_free=s['SpiritUnreserved'],failure_reason='unverified nonexistent anoint: Rock Solid' if no else rune_bad if rune_bad else '' if valid else 'native tree/attributes/spirit/skill validation')
  for t in (.25,.5,1,2,3,4,6,8):row['avg_if_success_every_'+str(t)]=v['activeDPS']*min(1,s['IgniteDuration']/t)
  rows.append(row)
save('Experiments.csv',rows)
unique=[r for r in rows if r['id']==r['first_xml'] and not r['historical_exact']]
legal=[r for r in unique if r['cap75']];vc=[r for r in legal if r['full_caps']]
keys=['light_active','avg_if_success_every_6','radius_model','ehp','phys_ward0','regen','move']
pareto=[r for r in vc if not any(all(z[k]>=r[k] for k in keys)and any(z[k]>r[k]for k in keys)for z in vc)]
save('Pareto.csv',pareto)
res=dict(native_wave_observations=len(rows),unique_exact_xml=len(shas),unique_new_vs_v23_archived_xml=len(unique),new_pass_native_and_75_res=len(legal),new_pass_full_caps=len(vc),pareto_full_cap=len(pareto),constraints=keys,shared_rune_limit_quarantine=[r['id'] for r in rows if r['failure_reason'].startswith('over-limit')],excluded_invalid_anoints=[r['id'] for r in rows if 'Rock Solid' in r['failure_reason']],dedup='Exact native input XML SHA within five waves and versus archived v2.3 primary/xml. Numerically equivalent outputs are not necessarily unique architectures.',method='Native gate is not proof of acquisition; all technical equipment remains unpriced as a basket.')
(S/'Counts.json').write_text(json.dumps(res,indent=2))
ff=sorted(f for f in (P/'Finalists').glob('*.xml') if f.stem!='B082');ids={f.stem for f in ff}
save('Finalists.csv',[r for r in rows if r['id'] in ids])
for f in ff:
 shutil.copy2(f,S/'Finalists'/f.name);(S/'Finalists'/(f.stem+'.txt')).write_text(base64.urlsafe_b64encode(zlib.compress(f.read_bytes(),9)).decode())
qa={}
for mode in ['stable','dev']:
 f=P/'Logs'/(mode+'.log');qq=list(lines(f,'REOPEN24'));qa[mode]={r['id']:r for r in qq}
 if f.exists():shutil.copy2(f,S/'Verification'/(mode+'.log'))
flat=[]
for k,d in qa.items():
 for i,r in d.items():
  if i not in ids:continue
  dd=dict(engine=k,id=i,skill=r['base'],source_slot=r['sourceSlot'],supports='; '.join(r['applied']),native_active=r['active'],light_active=r['light'],duration=r['duration'],radius=r['radius'],ehp=r['ehp'],regen=r['regen'],life=r['life'],ES=r['ES'],available_mana=r['mana'],attrs=' / '.join(map(str,r['attributes'])),attrs_needed=' / '.join(map(str,r['required'])),spirit_free=r['spirit'],points=r['points'],asc=r['asc'],runes=r['runes'],illegal=';'.join(r['illegal']),tabula=r['tabulaSockets'],SaveDB_bytes=r['saveBytes'])
  for a,v in sorted(r['pools'].items()):
   for t,hit in sorted(v.items()):dd[a+'_'+t]=hit
  flat.append(dd)
save('Verification/Native_Reopen_And_Pools.csv',flat)
aa=[]
for z in lines(P/'Logs/automation.log','AUTO_JSON'):
 i=Path(z['path']).stem;v=z.get('minion') or {};st=v.get('stats') or {};s=z['stats']
 aa.append(dict(fixture=i,main=z['id'],sub=z.get('minionRequest') or '',minion=v.get('id',''),hit_dps=st.get('TotalDPS',''),minion_speed=st.get('Speed',''),minion_cooldown=st.get('Cooldown',''),RF_native=s.get('ActiveRadiance',''),RF_light=z.get('corrected',{}).get('ActiveRadiance',''),spirit_free=s.get('SpiritUnreserved',''),ehp=s.get('TotalEHP',''),phys_ward0=s.get('PhysDry','')))
save('Automation/Native.csv',aa)
for f in (P/'Automation').glob('*.xml'):shutil.copy2(f,S/'Automation'/f.name)
for f in (P/'Method').glob('*'):
 if f.is_file():shutil.copy2(f,S/'Method'/f.name)
A=S/'Verification'/'Raw_Replays.tar.xz'
if True:
 with tarfile.open(A,'w:xz',preset=6) as a:
  for f in sorted((P/'Fixtures').glob('*.xml')):a.add(f,'Fixtures/'+f.name)
  for f in sorted((P/'Logs').glob('wave*.log')):a.add(f,'Logs/'+f.name)
  for f in [P/'Logs/automation.log',Path('/tmp/kitava-v23/primary/out/Reproduction/bench.lua')]:
   a.add(f,'Logs/'+f.name if f.suffix=='.log' else 'Method/'+f.name)
print(res);print('rows stable/dev',*[len(v) for v in qa.values()])
