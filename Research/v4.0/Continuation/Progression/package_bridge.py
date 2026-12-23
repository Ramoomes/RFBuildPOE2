"""Create separately named experimental HE products. Use native_entry.lua for Planner structure; decorate with real, readable gem gates, no invented support id. Inputs: work fixture folder, public Gem_Steps.csv, output dir. Two phases: xml and planner."""
import base64, csv, hashlib, json, sys, zlib,re
from pathlib import Path
import xml.etree.ElementTree as X
mode,fx,table,output=sys.argv[1:];fx=Path(fx);O=Path(output);O.mkdir(parents=True,exist_ok=True)
G={x['id']:x for x in csv.DictReader(open(table))}
radiance='Scouring Flame [Expedition] → Ignite III [V] → Magnified Area II [III] → Swift Affliction II [III] → Fire Mastery [V]'
aura="Despair → Vitality II [IV] → Heightened Curse [V] → Dialla’s Desire [Lineage] → Chaos Mastery [V]"
for fixture,name in [('BRIDGE_K17_both','V4_Auto_Double_Boon_B17_D17'),('BRIDGE_K19_B','V4_Auto_Double_Boon_B19_D18')]:
 a=G[fixture];b,d=map(int,[a['B'],a['D']]);lv=a['player_level_for_gems'];it=a['INT_required'];n=a['reselect_at_L100'];test=name+'.xml'
 title=f'Kitava · Лаборатория · Автопроклятие {b}/{d}'
 desc=f"Лаборатория: автоматический Despair при Blackflame. Не покупать полный комплект по этому файлу.\n\nBlasphemy {b} + вложенный Despair {d}, оба 20%. Нужно {it} INT; 112 из 121 Spirit. Нет Time of Need и Withering Presence.\n\nRadiance от Radiant Grief. Рецепт обеих связок и гнёзд наведением на шлем. Полный точный импорт в PoB: соседний XML/код."
 nextup=('Не продвигай оба камня до 18 только ради DPS: в этой сборке он тот же. Вложенный Despair 18 расширяет ауру до 4,2 м, если уже хватает характеристик. Следующий прирост у пары 19/18 либо 18/19.' if b==17 else 'Blasphemy 19 + Despair 18 (или 18 + 19) уже даёт урон пары 20/20 в этом опыте. Не оплачивай ещё два атрибута ради нулевой здесь прибавки. Сохрани вариант с восстановлением для тяжёлой карты.')
 gold=f'На исходном дереве заменить выбор STR → INT у {n} ранее взятых малых узлов; новых платных очков нет. У персонажа с достаточным INT это не нужно. Перевыбор на L100 ≈{int(a["estimated_Gold_if_paid_at_L100"]):,} Gold до округления NPC; не стоимость вещей.'.replace(',',' ')
 gates=f'Blasphemy: Uncut Spirit Gem {b}; Despair: Uncut Skill Gem {d}; оба обычного качества 20%. Вход для пары: уровень персонажа {lv}+, INT {it}. В самой лаборатории герой L100. Эффективный уровень Despair в PoB: {a["effective_Despair"]}.'
 sockets="На Blasphemy действительно нужны пять открытых гнёзд: сначала вложи Despair, затем ссылки. Lesser / Greater / Perfect Jeweller’s Orb для третьего / четвёртого / пятого гнезда соответствующего вырезанного камня. Линейный Dialla’s Desire не вырезается. Без нужных гнёзд, камней, резерва или атрибутов оставайся на своей основной HE3, ниже её полный эквивалент не обещан."
 skills=f"Radiance — предметный навык от Radiant Grief, Uncut для него нет. На этом шлеме базовый Radiance 19, эффективный 28. В полной конфигурации: {radiance}. У Radiance должны быть реальные гнёзда навыка: не путать с отверстиями под руны.\nBlasphemy: {aura}. Связанный Despair не применять вручную. Нет второго проклятия и нет прямой ручной атаки в этом тесте."
 evidence=f"Pinnacle L83, 0 Wither, уже горящая цель внутри ауры: {float(a['model_active']):,.0f} MODEL / {float(a['native_active']):,.0f} NATIVE active. Не подтверждены: суровый реальный бой, первый контакт и доступная цена корзины. Радиусы: Radiance {a['radiance_m']} м, проклятие {a['curse_m']} м. В прошлой HE3 остаётся Ember Fusillade для босса; эта лабораторная группа его не содержит."
 rewards="Если не получены обязательные награды: использовать Gembloom Skull (акт 1), Gemrot Skull (акт 3), Gemcrust Skull (акт 5) — суммарно 100 Spirit. Uhtred’s Boon (+10 Spirit) и Medved’s Boon (+5% к максимуму Life/Mana) здесь уже заработаны в Expedition; не выдаются за вход на карту. Остальной Spirit данной фикстуры — от исходной корзины, не от уровня. Вне комплекта заново проверяй доступный резерв."
 text='\n\n'.join([title,desc,gates,skills,sockets,rewards,gold,nextup,evidence,"Отмена: верни предыдущие группы Time of Need и Withering Presence и прежние атрибуты только при необходимости. Возврат атрибутов тоже может стоить Gold. Платный тест или игровой импорт за владельца не выполнялся."])
 if mode=='xml':
  t=X.parse(fx/(fixture+'.xml'));t.find('Notes').text=text
  t.write(O/test,encoding='utf-8',xml_declaration=True)
  raw=(O/test).read_bytes(); (O/(name+'.pob.txt')).write_bytes(base64.urlsafe_b64encode(zlib.compress(raw,9))+b'\n')
 elif mode=='planner':
  p=O/(name+'.build');obj=json.loads(p.read_bytes());obj.update(name=title,description=desc)
  source=next(g for g in obj['skills'] if g['id'].endswith('SkillGemBlasphemy'))
  good=[
    ('SupportGemVitalityTwo','Vitality II · Uncut Support IV · перед переходом проверь весь бюджет резерва.'),
    ('SupportGemHeightenedCurse','Heightened Curse · Uncut Support V · усиливает проклятие.'),
    ('SupportGemDiallasDesire','Dialla’s Desire · Lineage · нет тира Uncut. Не покупать ради этого опыта.'),
    ('SupportGemChaosMastery','Chaos Mastery · Uncut Support V · проверяй эффективный уровень Despair.')]
  arr=[]
  for raw,(tail,hint) in zip(source['support_skills'],good,strict=True):
   sid=raw if isinstance(raw,str) else raw['id'];assert sid.endswith(tail)
   arr.append(dict(id=sid,additional_text=hint))
  source.update(support_skills=arr,additional_text=f'<b>{{<gold>{{Автопроклятие · Blasphemy {b}}}}}\n{gates}\n<yellow>{{{aura}}}\n{sockets}')
  obj['skills']=[source,{'id':'Metadata/Items/Gems/SkillGemDespair','additional_text':f'Вырежи Despair {d} (Uncut Skill Gem {d}), обычные 20%. Вложи в Blasphemy, не применяй вручную. Эффективный уровень в PoB: {a["effective_Despair"]}. Не второй ручной навык.'}]
  slot=next(s for s in obj['inventory_slots'] if s['inventory_id']=='Helm1');slot['additional_text']=f'<b>{{<gold>{{Radiance от Radiant Grief}}}}\nБазовый 19, в этом комплекте 28. Не вырезается из Uncut.\n<yellow>{{{radiance}}}\n\n<b>{{<gold>{{Автопроклятие}}}}\n{gates}\n<yellow>{{{aura}}}\n{sockets}\n\n{nextup}'
  assert len(desc)<=450
  p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n')
 else: raise ValueError(mode)
