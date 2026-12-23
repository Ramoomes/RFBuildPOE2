"""Rebuild gem notes and concise card from actual selected XML and pinned catalog.
Preserve baseline gear/quest guidance, and never claim item skills need Uncut.
"""
import base64,csv,json,sys,zlib,re
from pathlib import Path
from xml.etree import ElementTree as E
base,repo,folder=map(Path,sys.argv[1:4]);db=json.load(open(repo/'Research/v2.4/Spirit/gem_catalogue.json'));ix={int(r['level']):r for r in csv.DictReader((base/'Human_Edition/INDEX.csv').open(encoding='utf-8-sig')) if r['type']=='Основной'}
rows=[];meta={}
for p in sorted(folder.glob('Kitava-v41-L*.xml')):
 root=E.parse(p).getroot();lv=int(root.find('Build').get('level'));old=E.parse(base/ix[lv]['xml']).getroot();oldnotes=old.findtext('Notes','');groups={};text=[]
 for g in root.find('Skills/SkillSet').findall('Skill'):
  if g.get('enabled')=='false' or not g.findall('Gem'):continue
  gems=[x for x in g.findall('Gem') if x.get('enabled')!='false'];first=gems[0];n=first.get('nameSpec');gl=int(first.get('level','1'));entry=db[n];raw=next((x for x in entry['levels'] if x[0]==gl),None)
  if g.get('source') or entry['type']=='Item/ascendancy':
   eff=min(19,next(v for v in reversed(range(1,21)) if entry['details']['levelData'][v-1]['levelRequirement']<=lv)); eff=min(eff,15) if n=='Solar Orb' else eff
   info=f'{n}: навык предмета, отдельный Uncut не нужен; эффективный уровень данного файла {eff} (XML raw {gl}), ограничен уровнем персонажа/предмета и атрибутами.'
  else:
   assert raw,(n,gl);info=f'{n} L{gl}: Uncut {entry["type"]} Gem {gl}, персонаж L{raw[1]}, STR/DEX/INT {raw[2]}/{raw[3]}/{raw[4]}, базовый Spirit {raw[5]}. Не повышай без требований и наличия камня.'
  first.set('note',info);sup=[];suptxt={};order=0
  for gem in gems[1:]:
   sn=gem.get('nameSpec');s=db[sn];order+=1
   if s['type']!='Support':
    gem.set('note','Вложенное активное умение, не обычная поддержка; Planner требует ручной вставки.');sup.append(sn);continue
   t=s['tier'];at=s.get('supportAttribute');st=s['levels'][0][5];tag=f'[{t}]' if t else '[Lineage]';note=f'{sn} {tag} — гнездо {order}; '+(f'Uncut Support Gem {t}; ' if t else 'специальный Lineage, не Uncut; ')+ (f'+5 {at} к требованиям; ' if at else '')+ (f'+{st} Spirit; ' if st else '')+'вставить лишь при наличии сокета и камня.';gem.set('note',note);sup.append(f'{sn} {tag}');suptxt[sn]=note
   rows.append(dict(level=lv,skill=n,skill_level=(eff if g.get('source') or entry['type']=='Item/ascendancy' else gl),skill_level_xml=gl,skill_requirements=info,slot_order=order,support=sn,uncut_tier=t if t else 'Lineage',support_attr=at,spirit_extra=st,requirements=note))
  desc=info+'\nПоддержки: '+(' → '.join(sup) if sup else 'нет')+'\nНе жди следующего пресета, если уже выпал необходимый камень и открыт сокет.';text.append(desc);groups[n]={'description':desc,'supports':suptxt,'list':sup}
 # Keep current selected notes, append original gear/quest-only lines and complete new active setup.
 gear=[l for l in oldnotes.splitlines()[1:] if not l.startswith(('Radiance:','Radiance от','Ember Fusillade:','Time of Need:'))]
 notes=root.findtext('Notes','');notes+='\n\nЭкипировка и награды прежнего этапа:\n'+'\n'.join(gear)+'\n\nТочный набор сейчас:\n'+'\n\n'.join(text)
 if lv>=65:notes+='\n\nЕсли мобы долго не загораются: сначала проверить Ignite и запас Spirit; опциональная Overwhelming Presence 30. Приоритет выживания — Vitality II, при реальных 148 Spirit возможна T/W/Blasphemy+Despair+Vitality I =140; не ставить тройку на исходном 100. В PoB вложить Despair в Blasphemy; Planner не восстанавливает мета-вложение. Выбирать уровень Despair по уровню монстров.'
 root.find('Notes').text=notes;raw=E.tostring(root,encoding='utf-8',xml_declaration=True);p.write_bytes(raw);p.with_suffix('.pob.txt').write_bytes(base64.urlsafe_b64encode(zlib.compress(raw,9))+b'\n')
 meta[p.stem]={'title':f'L{lv} · Основной · Kitava RF v4.1','groups':groups,'gear':gear,'notes':notes}
with (folder/'Skill_Table.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
(folder/'annotations.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2))
