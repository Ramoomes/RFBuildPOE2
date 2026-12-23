"""Create one new primary per control level from independently gated, no-affix
stage fixtures. No build geometry/equipment changes here; only exact notes and
future hints. A 150 Spirit role does not become an active group automatically."""
import sys,json,csv,base64,zlib,hashlib
from pathlib import Path
from xml.etree import ElementTree as E
stages,attrs,lookup,roles,repo,out=map(Path,sys.argv[1:7]);out.mkdir(parents=True,exist_ok=True)
db=json.loads((repo/'Research/v2.4/Spirit/gem_catalogue.json').read_text());db['Rage I']={'tier':1,'supportAttribute':'STR','levels':[[1,0,0,0,0,0,0,0]],'type':'Support'} # verified exact pinned Gems.lua; reqStr=100 Tier=1
m={x['level']:x for x in json.loads((attrs/'Stage_Mounts.json').read_text())};rows=list(csv.DictReader(lookup.open()));rr=list(csv.DictReader(roles.open()));audit=[];skills=[];cards={}
for p in sorted(stages.glob('L*.xml')):
 root=E.parse(p).getroot();lv=int(root.find('Build').get('level'));stage=m[lv];s=root.find('Skills/SkillSet');ginfo={};notes=[];allgroups=[]
 for g in s.findall('Skill'):
  if g.get('enabled')=='false' or g.get('set1')=='false':continue
  gems=[a for a in g.findall('Gem') if a.get('enabled')!='false'];
  if not gems:continue
  first=gems[0];n=first.get('nameSpec');v=int(first.get('level','1'));a=db[n];d=next((r for r in a['levels'] if r[0]==v),None);item=bool(g.get('source')) or a['type']=='Item/ascendancy'
  if item:detail=f'{n}: выдаётся предметом, уровень ограничен героем, предметом и атрибутами; отдельный Uncut не нужен.'
  else:
   assert d,(n,v);detail=f'{n} L{v} (Uncut {a["type"]} {v}; герой L{d[1]}, STR/DEX/INT {d[2]}/{d[3]}/{d[4]}; базовый Spirit {d[5]}). Повышай только при фактическом наличии камня и условиях.'
  first.set('note',detail);sup=[];snotes=[]
  for i,x in enumerate(gems[1:],1):
   sn=x.get('nameSpec');q=db[sn];tier=q['tier'];at=q.get('supportAttribute');sp=q['levels'][0][5];txt=f'{sn} [{tier if tier else "Lineage"}]: гнездо {i}, '+(f'Uncut Support {tier}, ' if tier else 'особый источник, ')+(f'+5 {at}, ' if at else '')+(f'+{sp} Spirit, ' if sp else '')+'если камень имеется и сокет открыт.';x.set('note',txt);sup.append(f'{sn} [{tier}]');snotes.append(txt)
   skills.append(dict(level=lv,skill=n,raw_level=v,source='item' if item else a['type'],slot=i,support=sn,tier=tier,required_support_color=at,spirit_extra=sp,acquisition='conditional possession, unlocked socket'))
  txt=detail+'\nПоддержки сейчас: '+(' → '.join(sup) if sup else 'нет')+'.\n'+'\n'.join(snotes);notes.append(txt);ginfo[n]={'detail':detail,'support_list':sup,'text':txt};allgroups.append(n)
 if lv>=16:
  candidates=[x for x in rows if int(x['level'])==lv and x['objective'] in ['Long_one_pass','long','Fast_contact','fast','Close_boss','close']];
  # lookup may use different names on reconstructed gaps. Find exactly distinct rows; no new calculation implied.
  allr=[x for x in rows if int(x['level'])==lv and int(x['slots'])>0];
  langs=sorted([x for x in allr if 'long' in x['objective'].lower() or 'one_pass' in x['objective'].lower()],key=lambda x:int(x['slots']));
  if not langs:langs=allr
  links=[]
  for slots in range(1,6):
   x=next((x for x in langs if int(x['slots'])==slots),None)
   if x:links.append(f'{slots} гн.: '+ ' → '.join(f'{n} [{t}]' for n,t in zip(x['order'].split('|'),x['tier_pattern'].split('|'))))
  rf='Radiance: условный порядок по реальному количеству гнёзд (проверенные модельные варианты, не гарантированные выпадения).\n'+'\n'.join(links)+'\nПриоритет: Ignite и Searing Flame; Eternal Flame сохраняет полный Ignite, Magnified Area расширяет радиус. На слабых пачках Fire Attunement [I] вместо Eternal Flame II, Swift Affliction II [III] при частом повторном наложении на босса. Если одно наложение не убивает цель, верни Eternal Flame. Не покупай пятое гнездо автоматически.'
 else:rf='Radiance только после Radiant Grief L16/25 DEX; пока не получен шлем, Rolling Slam и Boneshatter (по Heavy Stun), рабочее оружие по требованиям. Вставь Fire Attunement [I] и Rage I [I] только когда камни есть.'
 if lv in (16,20,25):rf+='\nПри 30 свободных Spirit и недоступных по INT T/W: Vitality I [I] можно вставить прямо в Radiance за20. Если сокетов только два, вместо Eternal Flame I (длительность поджога ниже); с реально открытым третьим сокетом оставить Eternal. При отсутствии камня — без расхода.'
 if lv>=45:rf+='\nЕсли враги именно долго не загораются, при четырёх сокетах отдельная проверенная условная замена Searing Flame III → Fire Attunement при сохранении Eternal Flame: L61 proxy накопления выше, активный и полный урон меньше. Верни Searing при устойчивом первом Ignite. Пятый Fire Attunement с Eternal сохраняет длительность, если сокет действительно открыт.'
 uni=next(x for x in rr if int(x['level'])==lv and x['role']=='universal');role_lines=[f"{x['role']}: {x['links']} ({x['reserved']} Spirit)" for x in rr if int(x['level'])==lv];st=stage['spirit_capacity'];used=stage['spirit_used'];a=stage['floor']
 spirit=f'Базовый сценарий с фактически полученными квестовыми наградами: {used}/{st} Spirit. Без Spirit на предметах. Не считать уровень героя доказательством получения черепов. После Gembloom/Gemrot/Gemcrust Skull +30/+30/+40; при недополученной награде сними резервирующие поддержки, затем второстепенные ауры.\nПри доступном уровне и ресурсе: '+str(uni['then_links'])+' при пороге '+str(uni['next_resource_threshold'])+' (если указан; не обязателен).\n'+ '\n'.join(role_lines)+'\nB+вложенный Despair минимум 60 q0; T/W/O по30. Четыре голых 150; 20q Blasphemy 145, не включать автоматически. Despair проверять по максимальному уровню врага. Vitality I [I] +20 или II [IV] +40; Clarity I [I] +10. Не обе версии одного семейства. OP снижает порог только в Presence; Wither не бесплатный при первом контакте. Используй Адаптация.html или optimizer.py с фактическим ресурсом.'
 attrs_text=f'Без обязательных атрибутов с вещей: модель дерева STR/DEX/INT {a[0]}/{a[1]}/{a[2]}. Если реальное значение ниже, уменьши уровни камней/сними требовательные поддержки. Searing Touch требует 31 INT; до этого обычный молот, Solar Orb не активен. Ember минимум L5/28 INT; достаточность повышений — по Raw_gem_thresholds.csv. Не переплачивай за INT только ради уровня навыка.'
 gear='Экипировка: Radiant Grief после получения, Blackflame и The Searing Touch только при фактическом наличии/допустимости. Белый корпус под Masterwork, простые руны/обычные базы; на картах базовый no-roll контроль НЕ закрывает сопротивления. Перед переходом добери реально 75/75/75 после штрафа, здоровье/броню, не снимай Tantalum без проверки. Это работоспособная конфигурация навыков при нехватке ресурсов, не обещание живучести без экипировки.'
 path='Не снимай готовые узлы ради небольших процентов; при дефиците INT переназначь только необходимые свободные атрибутные узлы, проверив STR/DEX. L70 и L80–90 маршруты v4.1 сохранены; L95/100 новый продолженный маршрут из L90 без возврата, не покупай прежние тупиковые STR 51821/21762. Если уже взяты старые узлы, возврат необязателен. Условные пути в Tree/REPORT_RU.md. Не сбрасывай дерево ради совпадения карточки.'
 if lv>=65:gear+=' На L65 контроль обычных имплиситов и 4 обычных рун даёт 75/52/52; дополнительные реальные +23 Cold/Lightning нужны. Не обещать, что конкретный ролл уже есть.'
 summary=f'L{lv} · Основной · Адаптивный Kitava RF v4.2\nSpirit {used}/{st} только при выполненных наградах; проверь своё число. STR/DEX/INT условно {a[0]}/{a[1]}/{a[2]} без роллов вещей.\n'+('Radiance: сначала Ignite, Searing Flame, Eternal Flame, Magnified Area по доступным гнёздам. ' if lv>=16 else 'Rolling Slam / Boneshatter до Radiant Grief. ')+ 'Точные навыки в разделе умений, развилки на шлеме/амулете. Перед картами кап стихийных сопротивлений.'
 assert len(summary)<=450,(lv,len(summary));long='\n\n'.join([summary,rf,spirit,attrs_text,gear,path,*notes]);root.find('Notes').text=long
 for ss in root.findall('Skills/SkillSet')[1:]:ss.set('title','УСЛОВНЫЕ: только при ресурсах, не активные');
 # keep candidate future disabled; avoid accidental switch enabling incompatible groups.
 for ss in root.findall('Skills/SkillSet')[1:]:
  for g in ss.findall('Skill'):g.set('enabled','false')
 s.set('title',f'L{lv} · базовые ресурсы; приобретение камней/предметов условно');name=f'Kitava-v42-L{lv:03}';raw=E.tostring(root,encoding='utf-8',xml_declaration=True);q=out/(name+'.xml');q.write_bytes(raw);q.with_suffix('.pob.txt').write_bytes(base64.urlsafe_b64encode(zlib.compress(raw,9))+b'\n');cards[name]={'title':f'L{lv} · Основной · Kitava RF v4.2','summary':summary,'groups':ginfo,'radiance':rf,'spirit':spirit,'attribute':attrs_text,'gear':gear,'tree':path};audit.append(dict(level=lv,source=p.name,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),xml_sha256=hashlib.sha256(raw).hexdigest(),spirit_capacity=st,spirit_used=used,base_attrs=a,active=allgroups,notes_length=len(long)))
assert len(audit)==22; (out/'cards.json').write_text(json.dumps(cards,ensure_ascii=False,indent=2));(out/'stage_manifest.json').write_text(json.dumps(audit,ensure_ascii=False,indent=2));
with (out/'Skills.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=skills[0]);w.writeheader();w.writerows(skills)
