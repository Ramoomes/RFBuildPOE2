"""Style native exported .build without inventing game IDs. Maintain the HE3
item-granted skill convention: detailed helmet/staff cards instead of normal gems.
"""
import json,sys,re
from pathlib import Path
from xml.etree import ElementTree as E
root=Path(sys.argv[1]);meta=json.loads((root/'annotations.json').read_text())
for p in sorted(root.glob('Kitava-v41-L*.build')):
 x=json.loads(p.read_text());
 if x.get('name','').startswith('Kitava v4.1 |'):continue # already styled; never prepend twice
 m=meta[p.stem];groups=m['groups'];title=m['title'];g=groups['Radiance'];t=groups['Time of Need'];w=groups['Withering Presence'];e=groups['Ember Fusillade'];l=int(re.search(r'L(\d+)',p.stem)[1]);slots={z['inventory_id']:z for z in x['inventory_slots'] if z.get('slot_x',0)==0}
 def link(name):return ' → '.join(groups[name]['list'])
 def fmt(n):return '<rgb(125, 210, 255)>{'+n+'}'
 def desc(n):return fmt(n)+'\n'+groups[n]['description']
 def prepend(slot,s):
  if slot in slots:slots[slot]['additional_text']=s+'\n\n'+slots[slot].get('additional_text','')
 summary=f'{title}\nRadiance: {link("Radiance")}\nTime of Need / Withering Presence: обнови уровни, точные требования в навыках.\nEmber Fusillade: повышай при достаточной INT. Solar Orb: 0 маны.\nСначала 75% стихийных сопротивлений на картах. Смотри шлем, посох, амулет.'
 assert len(summary)<=450,len(summary)
 x['name']='Kitava v4.1 | '+title;x['description']=summary
 prepend('Helm1',desc('Radiance')+'\nДля быстрых карт Eternal Flame II → Fire Attunement [I] только если обычные мобы успевают погибнуть от одного Ignite; для часто обновляемого Ignite — Swift Affliction II [III]. Меньше полный урон, возвращай Eternal Flame II, если цель выживает.\n3-е гнездо: Lesser; 4-е: Greater; пятое только после фактического открытия.')
 prepend('Weapon1',desc('Solar Orb')+'\nТолько от The Searing Touch. Considered Casting [II] вместо Controlled Destruction. Не складывать конкурирующие Ignite. Используй Solar Orb на редких/боссах; Ember опционален.')
 prepend('Amulet1',desc('Time of Need')+'\n'+desc('Withering Presence')+'\n30 Spirit каждый; Vitality I +20 или II +40, не оба. 148 отдельный бюджет, не этот шаблон. При 148: T+W+Blasphemy + Despair+Vitality I =140; только если хватает атрибутов/уровня цели, вложить Despair в Blasphemy. Overwhelming Presence 30: при медленном первом Ignite. Не покупай дорогие Lineage.')
 prepend('BodyArmour1','\n'.join(m['gear']))
 # The native serializer includes granted skills, but the established practical planner uses item slots to explain them.
 x['skills']=[z for z in x.get('skills',[]) if not any(k in z.get('id','') for k in ('SkillGemRadiance','SkillGemSolarOrb'))]
 for z in x['skills']:
  for n in ('Ember Fusillade','Time of Need','Withering Presence'):
   if ''.join(n.split()) in z.get('id',''):
    z['additional_text']=desc(n)
    if n=='Ember Fusillade':z['additional_text']+='\nУрон попадания независим; не складывать Ignite. Efficiency II [IV] если доступно четвёртое гнездо. При меньшей INT оставить предыдущий уровень.'
    if n=='Time of Need':z['additional_text']+='\nCooldown Recovery I [III] → II [IV], резерв не растёт.'
    if n=='Withering Presence':z['additional_text']+='\nProlonged Duration I [I] → II [III]. Стаки не начисляются заранее.'
 p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
