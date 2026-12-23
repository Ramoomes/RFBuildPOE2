"""Read exact active groups in each XML, never infer aura/retention from profile name.
Inputs two native stdout logs, a directory of exact inputs, and optional alias mapping.
Create a public aggregate: only numeric outputs, source XML content hash, gem group names.
"""
from pathlib import Path
import json,sys,xml.etree.ElementTree as E,hashlib
def read(f): return [json.loads(x.split('\t',1)[1]) for x in Path(f).read_text().splitlines() if x.startswith('FRONTIER_V4\t')]
def collect(s,d,xmls,alias=None):
 a,b=read(s),read(d);assert len(a) and a==b
 for r in a:
  f=Path(xmls)/(r['id']+'.xml')
  root=E.parse(f);ss=root.find('Skills');sid=ss.attrib.get('activeSkillSet','1');active=root.find(f".//Skills/SkillSet[@id='{sid}']")
  assert active is not None
  groups=[[g.get('nameSpec') for g in s.findall('Gem') if g.get('enabled','true')=='true' and g.get('nameSpec')] for s in active.findall('Skill') if s.get('enabled','true')=='true' and s.get('set1','true')=='true']
  tr=root.find('Tree');spec=tr.find("Spec") if tr is not None else None; assert spec is not None
  if len(tr.findall('Spec'))>1:spec=tr.findall('Spec')[int(tr.get('activeSpec','1'))-1]
  nodes=set(spec.get('nodes','').split(','))
  r['boons_required']=sum(n in nodes for n in ['57906','7753'])
  r['dialla_in_groups']=any("Dialla's Desire" in g for g in groups)
  r['blasphemy_link_slots']=max((len(g)-1 for g in groups if 'Blasphemy' in g),default=0)
  r['groups']=groups; r['source_xml_sha256']=hashlib.sha256(f.read_bytes()).hexdigest();r['source_id']=r['id'];r['id']=(alias or {}).get(r['id'],r['id'])
 return a
if __name__=='__main__':
 out=Path(sys.argv[1]);spec=json.loads(Path(sys.argv[2]).read_text())
 rows=[]
 for b in spec:rows.extend(collect(b['stable'],b['dev'],b['xmls'],b.get('alias')))
 assert len({r['id'] for r in rows})==len(rows)
 out.write_text(json.dumps({'stable':'fe64d19f40608af7595d4a737441c7651aa33e2f','dev':'e18d730c3521b3845ae0e251cbc07a4b3c8db9c7','scope':'Pinnacle L83, zero Wither; curse in effect. Missing depleted hits and typed Recoup expanded. Actual enabled groups from XML.','exact_stable_dev':rows},indent=2)+'\n')
