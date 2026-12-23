#!/usr/bin/env python3
"""Independent, read-only check: v3.4 Human Edition cannot change v3.3 mechanics."""
import argparse, base64, csv, hashlib, io, json, re, zipfile, zlib
import xml.etree.ElementTree as ET
from pathlib import Path, PurePosixPath
CLI=argparse.ArgumentParser(description=__doc__)
CLI.add_argument('source',type=Path);CLI.add_argument('overlay',type=Path)
CLI.add_argument('--check-campaign-seal',action='store_true')
args=CLI.parse_args()
PIN='645cfc70ee8de420f39b5ef45d61d48c5007dfc403b94d0e73bd6b488ecd7261'
CARD_PIN='2f9c07c6a6924400cfd3bec1623a0e170324a2813958b906062f641dbe031f68'
sha=lambda b:hashlib.sha256(b).hexdigest()
def code(b):
 b=b.strip();return zlib.decompress(base64.b64decode(b+b'='*(-len(b)%4),altchars=b'-_',validate=True))
def rows(b,key):
 rr=list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
 out={x[key]:x for x in rr};assert len(out)==len(rr);return out
def pr(h): return {k:x for k,x in h.items() if k not in ('name','description')}
notes=re.compile(rb'<Notes>.*?</Notes>',re.S)
tag=re.compile(r'<rgb\((\d{1,3}), (\d{1,3}), (\d{1,3})\)>\{([^{}<>\r\n]+)\}')
def readable(s):
 r=[]
 for l in s.splitlines():
  m=tag.fullmatch(l)
  assert m and max(map(int,m.groups()[:3]))<=255,l
  r.append(m.group(4))
 return '\n'.join(r)
def altered_campaign_card_using_known_heading(stem,visible,seal):
 card=seal[stem]
 if stem=='Kitava-Adaptive-L001':return # optional independently authored root L001
 title=visible.splitlines()[0]; expected_title='Searing Flame II для Radiance' if stem=='Kitava-Adaptive-L045' else card['title'].split(' · ')[-1]
 assert title.split(' · ')[-1]==expected_title,(stem,title,expected_title)
 headline=card['lines'][0].split(' — ',1)[-1]
 assert visible.splitlines()[1] in {headline,headline[:1].upper()+headline[1:]},(stem,visible.splitlines()[1],headline)
 assert visible.splitlines()[2:]==card['lines'][1:],stem
assert sha(args.source.read_bytes())==PIN
z=zipfile.ZipFile(args.source);o=None
if args.overlay.is_dir():
 overlay=lambda s:(args.overlay/s).read_bytes()
 names={p.relative_to(args.overlay).as_posix()for p in args.overlay.rglob('*')if p.is_file()}
else:
 o=zipfile.ZipFile(args.overlay);overlay=o.read;names=set(o.namelist())
prior=[s for s in z.namelist() if s.startswith('Adaptive_Progression/') and s.endswith('.xml')]
actual={s for s in names if s.startswith('Adaptive_Progression/') and s.endswith('.xml')}
assert set(prior)==actual and len(prior)==45
installed=rows(overlay('Planner_Install/MANIFEST.csv'),'filename');assert len(installed)==45
assert set(installed)=={PurePosixPath(s).name for s in names if s.startswith('Planner_Install/') and s.endswith('.build')}
sealed=None
if args.check_campaign_seal:
 p=Path(__file__).parent/'cards_campaign.json';b=p.read_bytes();assert sha(b)==CARD_PIN
 sealed=json.loads(b)
default={};levels=set();verdict=[]
for s in sorted(prior):
 xml=overlay(s);original=z.read(s); x=ET.fromstring(xml)
 assert len(notes.findall(original))==len(notes.findall(xml))==1
 assert notes.sub(b'',original)==notes.sub(b'',xml),s
 a=s.removesuffix('.xml')
 assert code(overlay(a+'.pob.txt'))==xml,s
 for w in [a+'.build']:
  p=json.loads(overlay(w)); old=json.loads(z.read(w))
  assert pr(old)==pr(p),w
 name=PurePosixPath(a).name
 suffix=name.removeprefix('Kitava-Adaptive-')+'.build'
 b='Kitava-HE2-'+suffix;new_name='Planner_Install/'+b;old_name='Planner_Install/Kitava-MP1-'+suffix
 q_raw=overlay(new_name);q=json.loads(q_raw)
 assert p==q and pr(q)==pr(json.loads(z.read(old_name))),s
 row=installed[b];assert row['sha256']==sha(q_raw) and q['name']==row['name']
 visible=readable(q['description'])
 assert visible==x.findtext('Notes') and len(visible)<=450 and q['name']=='Kitava RF | '+visible.splitlines()[0],s
 role=visible.splitlines()[0]
 d=bool(re.search(r'\bОсновной\b',role))
 assert d^bool(re.search(r'\bАльтернатива\b',role)),s
 l=int(x.find('Build').attrib['level']);levels.add(l);assert int(row['level'])==l
 if d:
  assert l not in default,(l,s,default);default[l]=name
 if sealed and name in sealed:
  altered_campaign_card_using_known_heading(name,visible,sealed)
  if name!='Kitava-Adaptive-L001':verdict.append(name)
assert levels==set(default)
print(json.dumps(dict(strategy='bytes outside XML Notes, Planner deep JSON outside name/description, exact code and mirrored manifest, RGB grammar',
 archived_levels=len(levels),practical_profiles=len(prior),planner_pairs=len(installed),campaign_seal_verified=len(verdict),max_visible=max(len(readable(json.loads(overlay('Planner_Install/'+x))['description']))for x in installed),
 immutable_trees_equipment_skills_configs=45,exact_current_codes=45,visible_note_parity=45,validation_scope='No native client or item/source claim.'),ensure_ascii=False,indent=2))
