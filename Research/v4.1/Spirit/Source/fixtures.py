"""python fixtures.py /path/to/v4.0/archive /path/to/repo BASE_OR_variants OUTDIR [baseline.jsonl]"""
import sys,pathlib,xml.etree.ElementTree as ET,json
P=pathlib.Path
archive,repo=P(sys.argv[1]),P(sys.argv[2]);mode=sys.argv[3];out=P(sys.argv[4]);out.mkdir(exist_ok=True,parents=True)
d=json.loads((repo/'Research/v2.4/Spirit/gem_catalogue.json').read_text())
d['Chaos Mastery']={'effect':'SupportChaosMasteryPlayer','variantId':'ChaosMasterySupport','id':'Metadata/Items/Gems/SkillGemChaosMasterySupport'}
control={}
if mode!='base':
 for line in P(sys.argv[5]).open():
  if not line.startswith('SP41\t'):continue
  r=json.loads(line.split('\t',1)[1]);control[r['level']]=r
def gem(g,n,l):
 a=d[n];ET.SubElement(g,'Gem',dict(nameSpec=n,gemId=a['id'],skillId=a['effect'],variantId=a['variantId'],enabled='true',quality='0',level=str(l)))
def group(ss,label,gs):
 g=ET.SubElement(ss,'Skill',dict(label=label,enabled='true',set1='true',set2='false',set3='false',mainActiveSkill='1',mainActiveSkillCalcs='1'))
 for n,l in gs:gem(g,n,l)
def legal(n,lv,r):
 return [g[0] for g in d[n]['levels'] if g[1]<=lv and g[2]<=r['Str'] and g[3]<=r['Dex'] and g[4]<=r['Int']]
for lev in range(45,91,5):
 src=next((archive/'PoB_Practical').glob(f'*/*L{lev:03}.xml'))
 if mode=='base':
  (out/f'S{lev}_A.xml').write_bytes(src.read_bytes());continue
 r=control[lev];lv=lambda n:legal(n,lev,r)
 t=max(lv('Time of Need'));w=max(lv('Withering Presence'))
 C='Cooldown Recovery II' if lev>=50 else 'Cooldown Recovery I'; W='Prolonged Duration II'
 b=lv('Blasphemy');des=lv('Despair'); recipes={'B0':([],None,[]),'V1':(['Vitality I'],None,[]),'V2':(['Vitality II'],None,[]),'C1':(['Clarity I'],None,[]),'Maps':(['Cannibalism I'],None,[]),'OP':([],None,[])}
 if b and des:
  recipes.update({'Dfloor':([],(min(b),min(des)),[]),'D':([],(max(b),max(des)),[]),'DT':([],(max(b),max(des)),[]),'DW':([],(max(b),max(des)),[]),'Donly':([],(max(b),max(des)),[]),'Darea':([],(max(b),max(des)),['Magnified Area II']),'Dstrong':([],(max(b),max(des)),['Heightened Curse']),'Dplus':([],(max(b),max(des)),['Chaos Mastery']),'DV1':(['Vitality I'],(max(b),max(des)),[]),'Dmana':(['Clarity I'],(max(b),max(des)),[]),'Dcombo':([],(max(b),max(des)),['Heightened Curse','Chaos Mastery'])})
 for tag,(extra,bd,sups) in recipes.items():
  x=ET.parse(src);ss=x.find('Skills/SkillSet')
  for g in list(ss.findall('Skill')):
   if g.find('Gem').get('nameSpec') in {'Despair','Time of Need','Withering Presence','Blasphemy','Overwhelming Presence'}:ss.remove(g)
  if tag not in ('DW','Donly'):group(ss,'Time of Need',[('Time of Need',t),(C,1)]+[(n,1) for n in extra])
  if tag not in ('DT','Donly'):group(ss,'Withering Presence',[('Withering Presence',w),(W,1)])
  if tag=='OP':group(ss,'Overwhelming Presence',[('Overwhelming Presence',max(lv('Overwhelming Presence')))])
  if bd:group(ss,'v41 curse',[('Blasphemy',bd[0]),('Despair',bd[1])]+[(n,1) for n in sups])
  x.write(out/f'S{lev}_{tag}.xml',encoding='utf-8',xml_declaration=True)
