"""Rebuild numeric v3.4 ladder from preserved v3.3 and v3.1 archives, not from live market."""
import argparse,csv,hashlib,io,json
from pathlib import Path
from zipfile import ZipFile
a=argparse.ArgumentParser();a.add_argument('--v33',type=Path,required=True);a.add_argument('--v31',type=Path,required=True);a.add_argument('--out',type=Path,required=True);t=a.parse_args();t.out.mkdir(parents=True,exist_ok=True)
z={k:ZipFile(v) for k,v in [('v33',t.v33),('v31',t.v31)]}
paths={
 'v31_bridge':('v31','Research/v3.1/Ladder/Bridge_Ladder.csv'),
 'v33_milestone':('v33','Research/v3.3/Economy/Milestone_Ladder.csv'),
 'v33_mid':('v33','Research/v3.3/Economy/Mid_Grid_Results.csv'),
 'v33_arch':('v33','Research/v3.3/Proof/Native_Alternatives.csv'),
 'v33_pairs':('v33','Research/v3.3/Economy/Mid_Grid_Pairs.csv'),
}
def raw(s): k,n=paths[s];return z[k].read(n)
def rows(s):return list(csv.DictReader(io.StringIO(raw(s).decode('utf-8-sig'))))
sets={s:{r[('profile' if s=='v33_milestone' else 'id')]:r for r in rows(s)} for s in paths if s!='v33_pairs'}
# Minimum listed items are tested gates, not a price or assertion that every lesser roll still passes.
spec=[
(20000,'v31_bridge','BR31_Shield_F4_Long','START_SHIELD','Ashcaller + Tawhoan Tower Shield; Radiant Grief L19; Fireflower +4 clean; Blackflame; Ornate Plate + Greater Body Rune.',
 'Уровень для конкретного щита 80; четыре реальные поддержки Radiance. Щит экземпляра с 7% PDR; Fireflower +4 не обязателен для продолжения кампании.',
 'Если Fireflower +4 недоступен, оставь The Searing Touch и Blackflame до пары wand+shield. Контроль +2 Fast достигает 20k на коротком окне, но проигрывает полному Ignite даже исходному без амулета.',
 'Защитный щит → только затем подходящий wand → Fireflower, если текущий кошелёк допускает.', 'Сохрани шлем/Blackflame/белое тело, имеющийся TST оставь для отката. Solar Orb исчезает при снятии TST.', 'После общей ветки L70 примерить Shield. Не сбрасывай дерево только ради числа 20k.', 'EARLY_UNPROTECTED'),
(50000,'v31_bridge','BR31_H117_R5Greater_Int','WHITE_H117','Runeseeker’s Call, обычный Runic Fork, точные 5 гнёзд и +100% effect, 5 Greater Desert Rune; Warlord Cuirass белый; Radiant Grief L19; Fireflower +4; Vaal Tower Shield.',
 'Runeseeker L65, обычные ровно 5 дырок; ориентир 121 STR / 25 DEX / 114 INT в H117. Белое тело, не случайный редкий Warlord: Smith’s Masterwork. Щит примера +3 max Fire, 7% PDR. Не складывай новый ward или шестой слот с чужого предмета.',
 'Пять уже имеющихся Lesser дают 55 373 на той же H117; докупать Perfect не нужно. Старый TST можно оставить до подходящего комплекта.',
 'Дожми атрибуты/щит и реальную доступность гнёзд → wand+5 Greater → белая броня с годной защитой; если купил готовое с рунами, не платить второй раз.',
 'В рамках щитового маршрута перенеси Radiant Grief, Blackflame, Fireflower; защитные вещи переноси только если сохранил капы.', 'Щитовая специализация; сопоставь свое дерево со всем H117, не копируй пассивки наугад.', 'WHITE_SHELL_MODEL'),
(100000,'v31_bridge','BR31_R7Safe_A','R7','Тот же 5 Greater Runeseeker, Fireflower +4, Radiant Grief L19, Blackflame; Cloak of Flame 50%, Vaal Tower Shield, Plate Belt.',
 'Щит испытания: +199 Life, +277 и 109% Armour, 8% PDR, +3 max Fire; 30% increased Block — отдельный corrupt контроля. Совпадение 2 сокетов и блока требует законной базы или подтверждённого исходника; обычный орб не даёт оба. Не покупай искусственно «точный минимум».',
 'Пять Lesser в том же R7 дают 85 583; оставь рабочий H117, если после замены белой брони на Cloak падает защита или кап.',
 'Сначала защитная пара Cloak+щит/резисты → только потом новый нагрудник вместо белого. +4 Chakra позже, если выгодно.', 'Оружие 5G, шлем, +4 и Blackflame сохраняются; белую броню держи до проверки.', 'При смене WHITE→R7 сравни деревья; часть Smith бонусов белого R7 не использует.', 'R7_TEMPLATE'),
(150000,'v33_mid','D29__5G__F4__2VNoPaleMegal','D29','Тот же 5 Greater Runeseeker и чистый +4; Radiant Grief L20; D29 shell (Entropy Rock, Entropy Twine, Dusk Spiral, Cloak of Flame 61%, Apocalypse Hold, Blackflame); 2 Voices и 2 обычных Ruby вместо Pale и Megalomaniac.',
 'Ruby-контроль: 10% Fire Damage / 10% Ignite Magnitude / 8% Life Regeneration Rate / +1 max Fire. Это обычные ruby группы, не Lightless/Ferocity. 108 STR / 55 DEX / 114 INT; свободно 12 Spirit; точные защитные вещи и Legacy уже присутствуют в исходном корпусе и не бесплатны.',
 'Если корпуса D29 или 2 Voices нет, не покупай ради круглого числа: останься R7, где проверено 100,8k; один Chakra на +4 даёт 108,0k.',
 'Сначала безопасные характеристики/щит; обычные Ruby предпочтительнее покупки Pale/Megalomaniac, если этот корпус уже есть; +6 и шестой сокет отложи.',
 'Оружие 5G, Fireflower +4, Blackflame остаются. Не переносить вслепую белое тело, редкие аффиксы, древо и меньший шлем R7.', 'R7→D29 это смена корпуса и дерева, не одиночная покупка. Внутри D29 при 150→250 дерево фиксировано.', 'D29_NO_750_GATE'),
(200000,'v33_mid','D29__5G__F6W__2VNoPaleMegal','D29','К конкретному 150k-корпусу добавить ровно исторический Fireflower +6 / +10 Spirit / 107 raw self-hit / Chakra of Sight.',
 'Оставить 5 Greater и 2 Voices, оба обычных Ruby; 108 STR / 55 DEX / 114 INT, 10 свободного Spirit. Исторический +6 не равен гарантированному лоту.',
 'Сохрани чистый +4 и результат около 160k до появления подходящего амулета. Не брать другой +6 с неизвестным Spirit или более тяжёлым self-hit старой цены.',
 'Сначала совпадение Fire/Spirit/ascendancy/caps и переносимость self-hit → потом амулет. Шестое гнездо пока не требуется.', 'Всё, кроме амулета, переносится в том же D29.', 'Нет смены; тот же shell, поддержка и точные слоты.', 'D29_SAME_SHELL'),
(250000,'v33_mid','D29__6GW__F6W__2VNoPaleMegal','D29','На прежней D29 поставить цельный Runemastered Runeseeker: 6 Greater Desert, +300 Runic Ward, +100% effect; оставить +6/Chakra и те же Ruby.',
 'Точно наблюдавшийся Ganja wand. Не делать шестой сокет из обычной 5-слотовой базы расчётом и не прибавлять Ward к другому Runemastered модификатору.',
 'Оставь 5 Greater/228,5k; шаг 250k можно пропустить, если приоритет купить защиту. Заменять руны Perfect ради 250k не требуется.',
 'Сверить точный wand/готовые руны/Gold, затем только покупать; на Dawn of Hunt/старом +200% не основывать расчёт.', 'Сохраняется весь D29, кроме wand.', 'Нет смены. Результат A/B относится лишь к D29 5G→6GW.', 'D29_SAME_SHELL'),
(300000,'v33_milestone','True5_DeepFast_Ordinary4Chakra_Lesser','TRUE5_DEEP','Обычный 5-slot Runeseeker с Lesser Desert; Fireflower +4 и Chakra; DeepFast shell, Radiant Grief L20, Blackflame и полноценный щит.',
 'Комплект DeepFast с теми же исходными спорными защитными вещами, не «купить только Lesser». У этого образца не пройдены 12k dry и 55k EHP. Не менять экипировку по одному предмету, пока не собран безопасный переход.',
 'Историческая exact мозаика G29 335k воспроизводится, но dry 6064/EHP 24239/125 HP/s, хуже по защите; не менять безопасный билд ради 300k. Если уже есть Greater — нет причины возвращаться к Lesser.',
 'Капы/реген/щит → затем фактический обычный +4/Chakra и руны, а не +6/зарезервированный 6GW.', 'Можно использовать старый 5-slot wand и Greater; если D29 уже вложен в 6GW, не покупать второй wand ради этого учебного варианта.', 'D29→True5 другой корпус и дерево; рост между строками не эффект одной вещи.', 'TRUE5_PROTECTED_FAIL'),
(400000,'v33_milestone','V33_P_0V_Decay_Protect_life','NO_VOICES','Runeseeker 6 Greater/+300 Ward, один Katla на Blacksteel Gauntlets, ordinary jewel без Voices/Ferocity/Lightless; защита Deep с Life-веткой.',
 'Перчатки контроля: +159 Life, 38% Ignite Magnitude, 27% ailment magnitude; +39 Cold/+39 Lightning/+26 Chaos. Ruby в гнезде Voices 12% Ele, 6% Area, +1 max Fire, 9% Regeneration. Требуются другие доказанные слоты: исходный Cloak/Fireflower/щит остаются HOLD.',
 'True5 +4/Chakra и пять Greater дают 420 494; dry 11947/EHP 51582 ниже deep-порога. Не считать это более безопасным вариантом; щадящая сравнимая 395 880 без Voices и даже без Katla уже выше всех порогов защиты в модели.',
 'Проверить 12k dry/кап/реген → рабочий щит и точные резисты → Katla и обычные jewels. Не покупать 2 Voices только ради пересечения 400k.',
 'Повторно работает конкретный Ganja 6GW от 250k, и Blackflame при подходящих роллах. Весь D29→NoVoices не переставляется одной покупкой.',
 'На точном дереве NO_VOICES три узла 53294/39594/51248 → 21716/9583/47316; не применять этот swap к другому дереву.', 'NUMERIC_PROTECTED_GEAR_HOLD'),
(500000,'v33_milestone','BR31_DeepFast_Witness6G','DEEP_FAST','Цельный Ganja 6 Greater/Ward, Fireflower +6/Chakra только с проверенным roll, DeepFast щит, Cloak of Flame, Radiant Grief L20, Blackflame; не переносить цифры на R7.',
 'Барьеры DeepFast сухой 12000, EHP 55000, regen 300, 3.7 м, 90/90/90/75. Точные исходные rares, кольцо и +6 остаются HOLD по полной корзине.',
 '5 Greater с +6 в True5 дали 566 552, dry 12041, но EHP 52019; не считать защищённым. Если нет подходящего комплекта, оставить 423k (без Voices).',
 'Сначала подтвердить полный предстоящий комплект и защиту → только затем 6GW/+6, если не куплены; ни Perfect, ни урезание защиты не обязательны ради 500k.',
 '6GW прежней ветки пропустить по стоимости, сохрани Blackflame если совпадает, DeepFast требует собственной связки остальных деталей.',
 'Новый профиль DeepFast, а не три узла NO_VOICES; действия между ними не одиночный A/B.', 'NUMERIC_PROTECTED_GEAR_HOLD'),
(750000,'v33_arch','V33_B_6G','DEEP_M7','На исходном MP_S_M7 оставить цельный Ganja 6 Greater/+300 Ward; остальной Deep M7 отдельно проверять: 4 Voices, 7 Emerald с одним Lightless 8/8, Prismatic, faster/Ferocity.',
 'Семь верхних jewels, точные support/квесты и защитные rares лишь условия лабораторного результата. Не считать нижний Lightless беспроблемной заменой. Не покупать 4 Voices или новые коррупции только ради числа.',
 'Оставь 400–500k или 2 Voices/6 Greater c 630 510 в соответствующем проверенном моделировании. 760k на 6 Greater — не основание платить за 6 Perfect.',
 'Перепроверить происхождение каждого rare/jewel и полную корзину → заново открыть PoB → только затем решить, нужен ли дорогой переход.',
 'Сохраняется Ganja 6GW; изменения остального корпуса не переносить на предыдущие ветки.',
 'MP_S_M7 защищённая модель; один именно weapon swap относительно 814859, дерево идентично. Остальную миграцию не считать A/B.', 'LAB_HOLD_NO_BUY'),
]
def norm(src,r):
 if src=='v31_bridge':ks=['corrected_active','native_active','one_ignite','ignite_s','depleted_physical','ehp','recovery','radius','resists','stable_dev_match']
 elif src=='v33_mid':ks=['model','native','one_ignite','ignite_s','dry','ehp','regen','radius','res','parity']
 elif src=='v33_arch':ks=['model_active','native_active','one_ignite','duration','dry_phys','ehp','regen','radiance_radius','resists',None]
 else:ks=['model','native','one_ignite','ignite_s','depleted','ehp','regen','radius','resists','pin']
 return dict(zip(['model_active','native_active','one_ignite','ignite_seconds','depleted_phys','ehp','permanent_regen','radius_metres','effective_resists','engine_evidence'],[r.get(k,'STABLE_ROW_ONLY') for k in ks]))
out=[]
for goal,src,profile,shell,gear,floors,cheap,order,carry,tree,status in spec:
 r=sets[src][profile];m=norm(src,r)
 assert float(m['model_active'])>=goal, (goal,profile)
 out.append(dict(target=goal,profile=profile,shell=shell,**m,source_archive=paths[src][0],source_file=paths[src][1],source_sha256=hashlib.sha256(raw(src)).hexdigest(),gear=gear,tested_floors=floors,cheap_or_skip=cheap,purchase_priority=order,carry_over=carry,tree_change=tree,status=status,market_finished='UNKNOWN',live='UNMEASURED'))
with (t.out/'Kitava_RF_Equipment_Ladder.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=out[0]);w.writeheader();w.writerows(out)
(t.out/'Ladder_Provenance.json').write_text(json.dumps({'scope':'historical model measurements, not current price or DPS per second in client','sources':{s:{'archive':p[0],'file':p[1],'sha256':hashlib.sha256(raw(s)).hexdigest()} for s,p in paths.items()},'rungs':[{'target':r['target'],'profile':r['profile'],'model':r['model_active'],'state':r['status']} for r in out]},indent=2,ensure_ascii=False))
