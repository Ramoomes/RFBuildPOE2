"""Apply HE concise card plus full conditional notes without inventing IDs."""
import json,sys,pathlib
p=pathlib.Path(sys.argv[1]);data=json.loads((p/'cards.json').read_text())
for f in sorted(p.glob('Kitava-v42-L*.build')):
 d=json.loads(f.read_text());m=data[f.stem];assert len(m['summary'])<=450;d['name']='Kitava v4.2 | '+m['title'];d['description']=m['summary'];g=m['groups'];slots={}
 for s in d['inventory_slots']:
  if s.get('slot_x',0)==0:slots[s['inventory_id']]=s
 def prepend(k,t):
  if k not in slots:
   el={'inventory_id':k,'slot_x':0,'additional_text':''};d['inventory_slots'].append(el);slots[k]=el
  el=slots[k];el['additional_text']=t+'\n\n'+el.get('additional_text','')
 prepend('Helm1',m['radiance']+('\n'+g['Radiance']['text'] if 'Radiance' in g else ''))
 prepend('Weapon1',m['attribute']+'\n'+(g['Solar Orb']['text'] if 'Solar Orb' in g else 'Solar Orb отключён до фактического посоха.'))
 prepend('Amulet1',m['spirit']);prepend('BodyArmour1',m['gear']+'\n'+m['tree'])
 # Item-granted skills in gear slot hints, consistent with HE3 native format.
 d['skills']=[z for z in d.get('skills',[]) if not ('SkillGemRadiance' in z.get('id','') or 'SkillGemSolarOrb' in z.get('id',''))]
 for z in d['skills']:
  note=z.get('additional_text','');n=next((n for n in g if n in note or ''.join(n.split()) in z.get('id','')),None)
  if n:z['additional_text']=g[n]['text']+'\n'+('Повышай при наличии соответствующего Uncut и атрибутов.' if n!='Ember Fusillade' else 'Третье/четвёртое гнездо по фактической доступности: Rapid Casting I [I] → II [IV], Efficiency I/II по тиру; при недостатке маны Efficiency. Не складывай Ignite с Radiance.')
 f.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n')
