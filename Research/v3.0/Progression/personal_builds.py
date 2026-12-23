#!/usr/bin/env python3
"""Create standalone private personal stages from preserved campaign XML, never edit originals."""
from pathlib import Path
from xml.etree import ElementTree as E
import argparse,base64,copy,hashlib,json,math,re,zlib
p=argparse.ArgumentParser(description=__doc__)
for k in ('prior','engine','gear','out'):p.add_argument(k,type=Path)
p.add_argument('--adjust',type=Path);p.add_argument('--readback',type=Path);a=p.parse_args()
gear=json.loads(a.gear.read_text());adjust={} if a.adjust is None else json.loads(a.adjust.read_text())
b=a.out;b.mkdir(parents=True,exist_ok=True)
proof={}
if a.readback:
 for line in a.readback.read_text().splitlines():
  if line.startswith('OWNER30\t'):
   rec0=json.loads(line.split('\t',1)[1]);proof[rec0['id']]=rec0
src=a.engine/'src/Data/Gems.lua'
catalog={}
for key,t in re.findall(r'\["(Metadata/Items/Gem[^"]+)"\] = \{\n(.*?)\n\t\},',src.read_text(),re.S):
 m=dict(re.findall(r'\b(name|grantedEffectId|variantId|gemType) = "([^"]+)"',t))
 n={k:int(v) for k,v in re.findall(r'\b(Tier|reqStr|reqDex|reqInt) = (\d+)',t)}
 if m.get('grantedEffectId'):
  cfg=dict(nameSpec=m['name'],skillId=m['grantedEffectId'],gemId=key,variantId=m.get('variantId',''),quality='0',
       enableGlobal1='true',enableGlobal2='true')
  catalog[m['grantedEffectId']]=(cfg,m,n)
def support(n):
 hits=[(k,g) for k,g in catalog.items() if g[1]['name']==n and g[1].get('gemType')=='Support']
 assert len(hits)==1,(n,len(hits));return hits[0]
LV=[0,0,3,6,10,14,18,22,26,31,36,41,46,52,58,64,66,72,78,84,90]
TONSTR=[0,0,0,0,0,0,0,0,38,45,51,58,64,72,80,88,91,98,106,114,122]
TONINT=[0,0,0,0,0,0,0,0,17,19,22,24,26,29,32,35,36,39,42,45,48]
SUPADD={'Vitality I':20,'Clarity I':10,'Warm Blooded':15,'Cannibalism I':15}
AREA={1:1,2:16,3:33,4:45,5:55}
ITEM={'RadiancePlayer','SolarOrbPlayer','SolarOrbAuraPlayer'}
PERSIST={'TimeOfNeedPlayer':30,'WitheringPresencePlayer':30}
def flags(el,name,state):
 return E.SubElement(el,name,dict(state))
def note_req(id,l):
 name,m,n=catalog[id]
 if id in ITEM:return 'даёт предмет, не Uncut; уровень см. при фактических атрибутах'
 lv=LV[l]
 def need(mult):
  if not mult:return 0
  req=math.floor((5+(lv-3)*1.7)*(mult/100)**.9+.5)+4
  return req if req>=8 else 0
 v=[need(n.get('req'+k,0)) for k in ('Str','Dex','Int')]
 if id=='TimeOfNeedPlayer':v=[TONSTR[l],0,TONINT[l]]
 which='Spirit' if id in PERSIST else 'Skill'
 return f'Uncut {which} L{l}; мин. L{lv}, STR/DEX/INT {"/".join(map(str,v))}, Spirit {PERSIST.get(id,0)}'
def supnote(name):
 k,(at,m,rec)=support(name);tier=rec['Tier'];mx=max(('Str','Dex','Int'),key=lambda x:rec.get('req'+x,0))
 return f'{name} (T{tier}, +5 {mx.upper()}'+(f', +{SUPADD[name]} Spirit' if name in SUPADD else '')+')'
def gem(gr,id,l,enabled=True,desc=''):
 k,m,n=catalog[id]
 return flags(gr,'Gem',dict(k,level=str(l),enabled=str(enabled).lower(),note=desc))
def source_skill(prototype,id):
 for g in prototype:
  el=g.find('Gem')
  if el is not None and el.get('skillId')==id and g.get('source'):return g
 return None
def sk(parent,id,l,names,source=None,on=True,title=None):
 attrs=dict(enabled=str(on).lower(),set1='true',set2='false',set3='false',
    mainActiveSkill='1',mainActiveSkillCalcs='1',includeInFullDPS='false',label=title or catalog[id][1]['name'])
 if source is not None:
  attrs.update({k:source.get(k) for k in ('source','slot') if source.get(k)})
 g=flags(parent,'Skill',attrs)
 gem(g,id,l,desc=note_req(id,l))
 for n in names:
  k,_=support(n);gem(g,k,1,desc=supnote(n))
 return g
rec={int(re.search(r'L(\d+)',x.name)[1]):x for x in (a.prior/'Campaign-REC-v1.3').glob('*.xml')}
meta=[]
for L in sorted(set(range(5,101,5))|{16}):
 id=f'Kitava-Personal-L{L:03}'
 if L<16:
  f=a.prior/'Public/PoB'/('L001.xml' if L==5 else 'L010.xml')
  anchor=1 if L==5 else 10
 else:
  anchor=max(i for i in rec if i<=L);f=rec[anchor]
 x=E.parse(f).getroot();old=x.find('Skills/SkillSet');proto=list(old)
 policy=adjust.get(str(L),{});av=gear.get(str(L),gear['20'])
 for old_group in proto:old.remove(old_group)
 old.set('title',f'L{L:03} · текущие');x.find('Skills').set('activeSkillSet','1')
 x.find('Build').set('level',str(L));x.find('Build').set('characterLevelAutoMode','false')
 x.find('Build').set('mainSocketGroup','1')
 future=flags(x.find('Skills'),'SkillSet',dict(id='2',title='БУДУЩИЕ: все группы выключены по умолчанию'))
 x.find('Tree/Spec').set('title',f'L{L:03} · прежнее дерево L{anchor}')
 now=[];later=[]
 def add(sid,n,links,source=None,**opts):
  if sid in policy.get('disable',[]):return None
  n=int(policy.get('level',{}).get(sid,n))
  links=[v for v in links if v not in policy.get('supports_off',{}).get(sid,[])]
  gr=sk(old,sid,n,links,source,**opts);now.append((sid,n,links));return gr
 def plan(sid,n,links,why):
  g=sk(future,sid,n,links,None,on=False,title=catalog[sid][1]['name']+' — '+why)
  if sid in ITEM:g.find('Gem').set('note',note_req(sid,n)+'; альтернативный набор для текущей группы предметного навыка')
  later.append((sid,n,links,why))
 if L<16:
  sl=1 if L==5 else 3
  add('RollingSlamPlayer',sl,['Fire Attunement']+(['Rage I'] if L>=10 else []))
  add('BoneshatterPlayer',sl,['Fire Attunement'] if L>=10 else [])
  plan('RadiancePlayer',19,['Ignite I','Eternal Flame I','Searing Flame I','Magnified Area I'],'с L16 после экипировки, третью/четвёртую после открытия сокетов')
  plan('EmberFusilladePlayer',5,['Controlled Destruction','Fire Attunement','Rapid Casting I','Efficiency I'],'требования L14/28 INT и Uncut Skill L5; 3/4 только после Jeweller')
 else:
  rad=source_skill(proto,'RadiancePlayer');assert rad is not None,L
  ign='Ignite I' if L<40 else 'Ignite II' if L<60 else 'Ignite III'
  et='Eternal Flame I' if L<40 else 'Eternal Flame II'
  sf='Searing Flame I' if L<40 else 'Searing Flame II' if L<50 else 'Searing Flame III'
  mag='Magnified Area I' if L<40 else 'Magnified Area II'
  full=[ign,et,sf,mag]
  n=2 if L<45 else 3 if L<65 else 4
  add('RadiancePlayer',int(rad.find('Gem').get('level','19')),full[:n],rad)
  plan('RadiancePlayer',19,full,'порядок 1–4; ставить только в открытые сокеты')
  if L<60:plan('RadiancePlayer',19,['Ignite III','Eternal Flame II','Searing Flame III','Magnified Area II'],'поздние тиры; заменить одноимённые I/II, не суммировать')
  e=5 if L<=20 else 7 if L<=40 else 8 if L<=55 else 10 if L<=70 else 11
  ember=['Controlled Destruction','Fire Attunement','Rapid Casting I' if L<50 else 'Rapid Casting II','Efficiency I' if L<50 else 'Efficiency II']
  ec=2 if L<45 else 3 if L<65 else 4
  add('EmberFusilladePlayer',e,ember[:ec])
  plan('EmberFusilladePlayer',e,ember,'Lesser для 3-го, Greater для 4-го; дешёвые Rapid Casting I + Efficiency I')
  s=source_skill(proto,'SolarOrbPlayer') or source_skill(proto,'SolarOrbAuraPlayer')
  if s is None:
   w=x.find('Items/ItemSet/Slot[@name="Weapon 1"]')
   if w is not None:
    wi=x.find(f'Items/Item[@id="{w.get("itemId")}"]')
    if wi is not None and 'The Searing Touch' in (wi.text or ''):
     rs=re.search(r'Grants Skill: Level (\d+) Solar Orb',wi.text); 
     if rs:
      s=E.Element('Skill',dict(source=f'Item:{w.get("itemId")}:The Searing Touch, Pyrophyte Staff',slot='Weapon 1'))
      gem(s,'SolarOrbPlayer',int(rs[1]))
  if s is not None:
   configured=min(int(s.find('Gem').get('level','18')),max(i for i,k in enumerate(LV[1:],1) if k<=L))
   sg=add('SolarOrbPlayer',configured,['Controlled Destruction','Magnified Area I'],s)
   if sg is not None:sg.find('Gem').set('gemId','Metadata/Items/Gem/SkillGemSolarOrb')
   plan('SolarOrbPlayer',18,['Controlled Destruction','Magnified Area II','Efficiency II'],'только пока посох экипирован; сначала Area I/Efficiency I')
  if L>=30:
   ton=8 if L<40 else 10
   add('TimeOfNeedPlayer',ton,['Cooldown Recovery I'] if L>=40 else [])
   plan('TimeOfNeedPlayer',ton,['Cooldown Recovery II','Vitality I','Clarity I'],'поздние тиры; Vitality+20 и Clarity+10 Spirit вместо второго навыка при 60, не вместе с Wither')
  if 20<=L<=25 or L>=40:
   add('WitheringPresencePlayer',4,['Prolonged Duration I'] if L>=45 else [])
   plan('WitheringPresencePlayer',7,['Prolonged Duration II'],'опционально после 60 Spirit с ToN, либо 30 без него; Int41; не считать 10 стаков')
  if L>=40:plan('DespairPlayer',18,['Magnified Area I','Efficiency I','Heightened Curse'],'ручной на Pinnacle L83 только с Uncut Skill ≥18 и 137 Int; бюджетно I/I, 3-й только если открыт')
  if 16<=L<=50:plan('FrostBombPlayer',1,['Magnified Area I','Efficiency I','Cooldown Recovery I'],'опциональный hit utility; Elemental Exposure не усиливает Chaos Ignite Blackflame')
 # Fix historical one-slot author overdraw in the NEW personal copy only.
 slots=x.find('Items/ItemSet')
 for n in list(slots):
  if n.tag=='Slot' and (n.get('name') or '').startswith('Charm '):
   if n.get('name')!='Charm 1':n.set('itemId','0')
   n.set('active','false')
 t=f'L{L:03} · Kitava RF | личный гайд\nДерево L{anchor} из сохранённой прогрессии; дерево не перераспределено. Если не все книжки/Trial взяты, отложи их очки.\n'
 t+='СЕЙЧАС — '+av['gear']+'\nЧАРМЫ — '+av['charms']+'\nВОСХОЖДЕНИЕ — '+av['ascendancy']+'\n'
 t+='НАВЫКИ СЕЙЧАС (порядок; T = тир Uncut Support):\n'
 for sid,n,ss in now:
  t+=f'• {catalog[sid][1]["name"]} L{n}: {note_req(sid,n)}; '+(' → '.join(map(supnote,ss)) if ss else 'без обязательных поддержек')+'\n'
 if L>=16:t+='Radiance/Ember: по 4 места в первом будущем наборе каждого. В этом плане установлены только доступные по этапу; если нет видимого 3/4-го сокета, отключи последнюю поддержку. Ignite I→II→III; Eternal Flame I→II; Searing Flame I→II→III; Magnified Area I→II. Ember Rapid Casting I→II, Efficiency I→II. Не ставь две версии одной семьи.\n'
 if L>=30:t+='Time of Need = 30 Spirit. Withering Presence = ещё 30. С 60 Spirit замены на Vitality I (+20) / Clarity I (+10) опциональны ВМЕСТО Withering; CDR не создаёт лишние заряды или постоянное лечение.\n'
 if any(sid in PERSIST for sid in policy.get('disable',[])):t+='Постоянные из набора «БУДУЩИЕ» не считаются активными, пока фактические Spirit и атрибуты не подходят.\n'
 t+='БУДУЩИЕ (не активировать одновременно):\n'
 for sid,n,ss,why in later:
  t+=f'• {catalog[sid][1]["name"]}: {note_req(sid,n)}; '+' → '.join(map(supnote,ss))+'; '+why+'.\n'
 t+='СЛЕДУЮЩИЙ ШАГ — '+av['next']+'\nПорядок сокетов: хорошая существующая база → руна; слот поддержки проверять отдельно, Lesser/Greater Jeweller (примерно районы 25/45, drop не гарантирован). Не считать саппорт доступным до нужного района/его получения.\n'
 if id in proof:
  verified=proof[id]
  ints='/'.join(map(str,verified['attr']));req='/'.join(map(str,verified['req']))
  t+=f'НАТИВНАЯ ПРОВЕРКА ЭТОГО ПРЕСЕТА: STR/DEX/INT {ints}, минимум с экипировкой и поддержками {req}; Spirit {verified["spirit"]}, занято {verified["reserved"]}, свободно {verified["free"]}. Это значения шаблона, не текущего персонажа.\n'
  t+='Фактически рассчитанные уровни PoB: '+', '.join(catalog[sid][1]['name']+' L'+str(verified['active'][sid]['level']) for sid,_,_ in now if sid in verified['active'])+'.\n'
 nts=x.find('Notes')
 if nts is None:nts=E.SubElement(x,'Notes')
 nts.text=t
 # Embed local hints in PoB item view; paths and original owner snapshot stay out of repo.
 for slot_name,tip in [('Helmet','Radiance: предметный навык. Приоритет поддержек и точные тиры в Notes.'),('Belt',av['charms']),('Body Armour',av['gear'])]:
  e0=slots.find(f'Slot[@name="{slot_name}"]')
  if e0 is not None:e0.set('note',tip)
 raw=E.tostring(x,encoding='utf-8',xml_declaration=True)
 path=b/(id+'.xml');path.write_bytes(raw)
 code=base64.urlsafe_b64encode(zlib.compress(raw,9)).rstrip(b'=')
 path.with_suffix('.pob.txt').write_bytes(code+b'\n')
 # Guarantee raw tree is byte-equivalent canonically except its title and no new passive ID.
 y=E.parse(f).find('Tree/Spec')
 x0=E.fromstring(raw).find('Tree/Spec')
 assert x0.get('nodes')==y.get('nodes')
 assert x0.get('ascendClassId')==y.get('ascendClassId')
 assert all(g.get('enabled')=='false' for g in future.findall('Skill'))
 meta.append(dict(id=id,level=L,tree_anchor=anchor,source=f.relative_to(a.prior).as_posix(),now=now,future=later,sha256=hashlib.sha256(raw).hexdigest()))
(b/'Personal_Index.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n')
print(len(meta),'personal standalone PoB files; REC input never rewritten')
