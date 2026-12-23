"""QA for exact saved PoB/compact codes and native effect registrations, family & colour feasibility.
Use: python verify_loadouts.py ENGINE_SRC REVIEW_LOG XML... . Does not infer client sockets.
"""
import sys,re,json,base64,zlib,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from xml.etree import ElementTree as X
def h(b):return hashlib.sha256(b).hexdigest()
def grep(text,p,default=None):
 m=re.search(p,text);return m.group(1) if m else default
def blocks(text,pattern):
 return {k:v for k,v in re.findall(pattern,text,re.M|re.S)}
def run(engine,log,files):
 gems=blocks((engine/'Data/Gems.lua').read_text(),r'^\t\["([^"]+)"\] = \{\n(.*?)^\t\},?$')
 for v in list(gems.values()):
  alias=grep(v,r'gameId = "([^"]+)"')
  if alias:gems.setdefault(alias,v)
 effects={k:v for f in (engine/'Data/Skills').glob('*.lua') for k,v in blocks(f.read_text(),r'^skills\["([^"]+)"\] = \{\n(.*?)^\}').items()}
 rows={r['profile']:r for l in log.read_text().splitlines() if l.startswith('V41_REVIEW ') for r in [json.loads(l.split(' ',1)[1])]}
 out=[]
 for path in files:
  row=rows[path.name]; raw=path.read_bytes();code=path.with_suffix('.pob.txt').read_bytes().strip()
  assert zlib.decompress(base64.urlsafe_b64decode(code+b'='*(-len(code)%4)))==raw,path
  root=X.fromstring(raw); S=root.find('Skills'); st=S.find("SkillSet[@id='%s']"%S.attrib['activeSkillSet'])
  actual=defaultdict(set)
  for s in row['skills']:actual[s['effect']].update(s['supports'])
  stats=Counter();lineage=Counter();errors=[]; locked=[];total=0
  for group in st.findall('Skill'):
   if group.get('enabled')=='false' or group.get('set1')=='false':continue
   members=[g for g in group.findall('Gem') if g.get('enabled')!='false']
   if not members:continue
   supports=[];prim=[]; families=set()
   for gem in members:
    gid=gem.get('gemId') or gem.get('gemID');eid=gem.get('skillId')
    if not gid or gid not in gems or eid not in effects: errors.append('unresolved '+str((gid,eid)));continue
    gm=gems[gid];eff=effects[eid]
    if grep(gm,r'grantedEffectId = "([^"]+)"')!=eid:errors.append('metadata/effect mismatch: '+str((gid,eid)))
    if 'support = true' not in eff:prim.append(eid);continue
    fam=set(re.findall(r'"([^"]+)"',grep(eff,r'gemFamily\s*=\s*\{(.*?)\}', '')))
    if not fam: errors.append('no family entry: '+eid)
    if families&fam:errors.append('overlapping families: '+str(sorted(families&fam)))
    families|=fam
    if 'cannotSupportItemSkill = true' in eff and group.get('source','').startswith('Item'):errors.append('cannot support item '+eid)
    if 'lineage = true' in gm:lineage[eid]+=1
    color=int(grep(eff,r'color = (\d+)',0))
    if color in (1,2,3):stats[color]+=5
    else:locked.append([eid,'nonstandard colour; manual check'])
    supports.append(eid)
   if len(members)>6:errors.append('over five sockets')
   if len(prim)>1 and 'BlasphemyPlayer' not in prim:locked.append([prim,'multi-active check needed'])
   for e in supports:
    if not any(e in actual[k] for k in prim):errors.append('not applied to any active skill in group: '+str((e,prim)))
   total+=len(supports)
  for i,num in stats.items():
   if row['defense']['attr'][i-1]<num:errors.append('colour capacity exceeded '+str((i,num)))
  if max(lineage.values(),default=0)>1:errors.append('same Lineage repeated')
  if row['defense']['free']<0:errors.append('negative Spirit')
  if any(have<need for have,need in zip(row['defense']['attr'],row['defense']['req'])):errors.append('attribute requirement')
  if row['tree']['disconnected']:errors.append('disconnected tree')
  if not root.findtext('Notes','').strip():errors.append('missing Notes')
  out.append(dict(id=path.name,sha256=h(raw),exact_code=True,supports_count=total,colour_minimum=[stats[i] for i in (1,2,3)],errors=errors,manual_checks=locked,actual_sockets_client_confirmed=False))
 return out
if __name__=='__main__':
 res=run(Path(sys.argv[1]),Path(sys.argv[2]),list(map(Path,sys.argv[3:])));print(json.dumps(res,ensure_ascii=False,indent=2))
 sys.exit(1 if any(r['errors'] for r in res) else 0)
