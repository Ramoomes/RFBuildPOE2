"""Canonicalize only known ordinary gem metadata IDs using pinned Gems.lua.
Preserve item-grant skillId-only form: adding ordinary gemId to a granted skill
can break source association. Fail on ambiguity; keep exact before/after ledger."""
from pathlib import Path
import sys,re,json,hashlib,base64,zlib
from xml.etree import ElementTree as E
engine,folder=map(Path,sys.argv[1:]);src=(engine/'Data/Gems.lua').read_text();db={}
for gid,body in re.findall(r'\["(Metadata/Items/Gem[^"]+)"\] = \{\n(.*?)\n\t\},',src,re.S):
 row=dict(re.findall(r'\b(name|gameId|grantedEffectId|variantId) = "([^"]+)"',body));row['gid']=gid;db[gid]=row
changes=[];audit=[]
for p in sorted(folder.glob('Kitava-v42-L*.xml')):
 r=E.parse(p).getroot();n=0
 for ss in r.findall('Skills/SkillSet'):
  for group in ss.findall('Skill'):
   if group.get('enabled')=='false':continue
   for j,g in enumerate(group.findall('Gem')):
    if g.get('enabled')=='false' or (j==0 and group.get('source','').startswith('Item:')):continue
    gid=g.get('gemId');sid=g.get('skillId');variant=g.get('variantId');name=g.get('nameSpec')
    if gid in db and db[gid].get('grantedEffectId')==sid:continue
    opts=[x for x in db.values() if x.get('grantedEffectId')==sid and x.get('name')==name]
    opts=[x for x in opts if x.get('variantId')==variant] or opts
    assert len(opts)==1,(p.name,name,sid,variant,opts)
    x=opts[0];g.set('gemId',x['gid']);g.set('variantId',x.get('variantId',''));changes.append(dict(file=p.name,name=name,old=gid,new=x['gid']));n+=1
 if n:
  raw=E.tostring(r,encoding='utf-8',xml_declaration=True);p.write_bytes(raw);p.with_suffix('.pob.txt').write_bytes(base64.urlsafe_b64encode(zlib.compress(raw,9))+b'\n')
 audit.append({'level':int(p.stem[-3:]),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
manifest=folder/'stage_manifest.json';a=json.loads(manifest.read_text());d={q['level']:q['sha256'] for q in audit}
for q in a:q['xml_sha256']=d[q['level']]
manifest.write_text(json.dumps(a,ensure_ascii=False,indent=2));(folder/'Canonical_ID_Changes.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2));print('canonicalized',len(changes),'ordinary active gem ids')
