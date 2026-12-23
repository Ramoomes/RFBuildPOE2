#!/usr/bin/env python3
"""Copy release subset and package complete economic reproduction controls."""
import csv,hashlib,json,re,tarfile,io,shutil,sys,base64,zlib,xml.etree.ElementTree as ET
from pathlib import Path
P=Path(__file__).resolve().parent; out=P/'delivery'; out.mkdir(exist_ok=True)
for d in ('Finals','Sources','QA','Comparators','Evidence'): (out/d).mkdir(exist_ok=True)
digest=lambda x:hashlib.sha256(x).hexdigest()
core=['MARKET_RU.md','COMPETITORS_RU.md','Budget_Tier_Candidates.csv','Budget_Slot_BOM.csv','Market_Native_A_B.csv','Stash_Aggregates.csv','Stash_Aggregates_Selected.json','GGG_Exchange_16z_Selected.json','GGG_Exchange_16z.csv','Fixture_Manifest.json']
for p in core:shutil.copyfile(P/p,out/p)
for p in ('cash24.py','cost24_fixtures.py','render24.py','economic_import.lua','package24.py'):shutil.copyfile(P/p,out/'Sources'/p)
selected={'Repair_Basic_Ash1_Cloak_FF2','Q048_Ash2','Joint_S024_noVoices_Ash1_FF4','Repair_S029_G0_C0_FF4','Anoint_S024_Ash1_C0_noVoices','Anoint_S017_Ash2_C0_noVoices'}
tiers=list(csv.DictReader((P/'Budget_Tier_Candidates.csv').open()))
for x in tiers:
 assert x['legal_gate']=='True' and x['resist75_gate']=='True'
 selected.add(x['candidate'])
for n in sorted(selected):
 x=P/'Builds'/(n+'.xml'); k=P/'Builds'/(n+'.pob.txt'); c=k.read_bytes().strip()
 assert zlib.decompress(base64.urlsafe_b64decode(c+b'='*((-len(c))%4)))==x.read_bytes()
 for p in (x,k): shutil.copyfile(p,out/'Finals'/p.name)
for p0 in (P/'Comparators').iterdir():shutil.copyfile(p0,out/'Comparators'/p0.name)
def scrub(raw):
 return raw.replace(str(P).encode()+b'/',b'').replace(b'/tmp/kitava-v23/new/Global/Reproduction/',b'Research/v2.3/Global/Reproduction/').replace(b'/tmp/kitava-v23/previous/',b'')
for p in ('Import_Stable.log','Import_Dev.log','Anoint_Import_Stable.log','Anoint_Import_Dev.log','Rune_And_Resources_Stable.log','Competitors_Isolated_Stable.log'):
 q=P/p
 if q.exists(): (out/'QA'/p).write_bytes(scrub(q.read_bytes()))
raw=P/'raw'
for p in ('captured_at.txt','official_trade_status.txt','leagues.json'):shutil.copyfile(raw/p,out/'Evidence'/p)
manifest={str(p.name):{'sha256':digest(p.read_bytes()),'bytes':p.stat().st_size} for p in sorted(raw.iterdir())}
(out/'Evidence/Raw_SHA256.json').write_text(json.dumps(manifest,indent=2)+'\n')
with tarfile.open(out/'Evidence/Replays_and_Evidence.tar.xz','w:xz',preset=6) as tg:
 def add(name,bytes_):
  i=tarfile.TarInfo(str(name));i.size=len(bytes_);i.mtime=0;tg.addfile(i,io.BytesIO(bytes_))
 for p in sorted((P/'Builds').iterdir()):
  b=p.read_bytes()
  if p.suffix=='.xml':ET.fromstring(b)
  add('Builds'/Path(p.name),b)
 for p in sorted(P.glob('Budget*.log')):add('Logs'/Path(p.name),scrub(p.read_bytes()))
 for p in sorted(raw.iterdir()):add('raw'/Path(p.name),p.read_bytes())
with tarfile.open(out/'Evidence/Replays_and_Evidence.tar.xz','r:xz') as tg:
 assert len(tg.getnames())==len(list((P/'Builds').iterdir()))+len(list(P.glob('Budget*.log')))+len(list(raw.iterdir()))
 for n in tg.getnames():
  f=tg.extractfile(n);b=f.read()
  if n.startswith('raw/'):assert digest(b)==manifest[Path(n).name]['sha256']
logs=[p for p in P.glob('Budget*.log')]
def cnt(p,s):return p.read_text().count(s+'\t')
counts={'fixtures_files':len(list((P/'Builds').glob('*.xml'))),
 'distinct_xml_hashes':len({d['xml_sha256'] for d in json.loads((P/'Fixture_Manifest.json').read_text())}),
 'stable_measurements':sum(cnt(p,'MODEL_JSON') for p in logs if 'Stable' in p.name),'dev_replays':sum(cnt(p,'MODEL_JSON') for p in logs if 'Dev' in p.name),
 'stable_actual_import_reopen':cnt(P/'Import_Stable.log','IMPORT_PASS')+(cnt(P/'Anoint_Import_Stable.log','IMPORT_PASS') if (P/'Anoint_Import_Stable.log').exists() else 0),'dev_actual_import_reopen':(cnt(P/'Import_Dev.log','IMPORT_PASS')+(cnt(P/'Anoint_Import_Dev.log','IMPORT_PASS') if (P/'Anoint_Import_Dev.log').exists() else 0)) if (P/'Import_Dev.log').exists() else 0,
 'rune_check_cases':cnt(P/'Rune_And_Resources_Stable.log','CHECK') if (P/'Rune_And_Resources_Stable.log').exists() else 0,'budget_targets_with_verified_current_complete_price':0,
 'official_poe2_trade_anonymous_status':'403 cloudflare challenge; not bypassed'}
rr=[i for i in csv.DictReader((P/'Market_Native_A_B.csv').open())]
S={r['case']:r for r in rr if r['engine']=='Stable'}
D={r['case']:r for r in rr if r['engine']=='Dev'}
columns=('light','active','EHP','dry_phys','duration','radius','freeSpirit')
assert all(all(d[c]==S[k][c] for c in columns) for k,d in D.items())
counts['stable_dev_metrics_exact_matches']=len(D)
if (P/'Rune_And_Resources_Stable.log').exists():
 for l in (P/'Rune_And_Resources_Stable.log').read_text().splitlines():
  if l.startswith('CHECK\t'):assert json.loads(l.partition('\t')[2])['invalid']==[]
(out/'QA/Counts.json').write_text(json.dumps(counts,indent=2)+'\n')
m=[]
for p in sorted(out.rglob('*')):
 if p.is_file() and p.name!='SHA256SUMS.txt':m.append(digest(p.read_bytes())+'  '+str(p.relative_to(out)))
(out/'SHA256SUMS.txt').write_text('\n'.join(m)+'\n')
print(json.dumps(counts,indent=2));print(len(m),'delivered files; compressed replay',(out/'Evidence/Replays_and_Evidence.tar.xz').stat().st_size)
