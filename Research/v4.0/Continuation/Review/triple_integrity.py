"""Audit only frozen triple profiles. No game account, no mutation, no trade."""
from pathlib import Path
import base64,hashlib,json,sys,xml.etree.ElementTree as E,zlib
def run(d):
 out=[]
 for p in sorted(d.glob('V4_Triple_*.xml')):
  raw=p.read_bytes();x=E.fromstring(raw);sp=x.find('Tree/Spec');nodes=set(sp.get('nodes').split(','));o=sp.find('Overrides/AttributeOverride')
  groups=[set(filter(None,o.get(k,'').split(','))) for k in ('strNodes','dexNodes','intNodes')]
  assert all(v<=nodes for v in groups), f'{p.stem}: stale passive attribute choices'
  assert all(not (groups[i] & groups[j]) for i in range(3) for j in range(i)), f'{p.stem}: same attribute twice'
  code=b''.join(p.with_suffix('.pob.txt').read_bytes().split())
  assert zlib.decompress(base64.urlsafe_b64decode(code+b'='*(-len(code)%4))) == raw
  enabled={}
  for g in x.findall('.//SkillSet/Skill'):
   if g.get('enabled','true')=='true':
    gg=[q for q in g.findall('Gem') if q.get('enabled','true')=='true']
    if gg: enabled[gg[0].get('nameSpec')]=[(q.get('nameSpec'),int(q.get('level'))) for q in gg]
  assert {k for k in enabled}>={'Radiance','Time of Need','Blasphemy','Withering Presence'}
  assert any(n=='Despair' for n,l in enabled['Blasphemy'])
  assert ('Cooldown Recovery II',1) in enabled['Time of Need'] and ('Prolonged Duration I',1) in enabled['Withering Presence']
  card=p.with_suffix('.build'); doc=json.loads(card.read_bytes())
  skills={q['id'].split('/')[-1]: q for q in doc['skills']}
  rn=skills['SkillGemRadiance']; bs=skills['SkillGemBlasphemy']; tn=skills['SkillGemTimeOfNeed']; wp=skills['SkillGemWitheringPresence']
  def ids(q): return [i.split('/')[-1] if isinstance(i,str) else i['id'].split('/')[-1] for i in q.get('support_skills',[])]
  assert all(q in rn['additional_text'] for q in ('Radiant Grief','L19','L28','Uncut Gem не нужен'))
  assert ids(rn)==['SupportGemScouringFlame','SupportGemIgnitionThree','SupportGemMagnifiedEffectTwo','SupportGemSwiftAfflictionTwo','SupportGemFireMastery']
  assert 'Вложи АКТИВНЫЙ Despair' in bs['additional_text'] and 'Импорт не восстанавливает вложенное' in bs['additional_text']
  assert 'Despair L'+str(enabled['Blasphemy'][1][1]) in doc['description']
  assert set(ids(bs))==({'SupportGemChaosMastery'}|({'SupportGemDiallasDesire'} if any(n=="Dialla's Desire" for n,l in enabled['Blasphemy']) else set()))
  assert ids(wp)==['SupportGemPersistence'] and ids(tn)==['SupportGemIngenuityTwo']
  out.append({'file':p.name,'active':enabled,'levels_are_source_gem_not_effective':True,'allocated_attribute_choices_only':True,'unique_attribute_choice':True,'xml_equals_import_code':True,'planner_sha256':hashlib.sha256(card.read_bytes()).hexdigest(),'planner_support_ids_match':True,'planner_radiance_note_source_L19_effective_L28':True,'planner_active_despair_manual_embedding_instruction':True,'skill_form':'PoB XML and native .build import, not game','sha256':hashlib.sha256(raw).hexdigest()})
 assert out
 return out
if __name__=='__main__': print(json.dumps(run(Path(sys.argv[1])),indent=2,ensure_ascii=False))
