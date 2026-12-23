# Kitava RF v3.3 · самоцветы, точный состав и цена попытки

Контроль: ab8ff01c73e83d79bc832d05a441ef162c7075cd, v3.2 MP_S_M7 (814 859 MODEL / 698 451 NATIVE). Шкала доказательств: **GAME DATA** — группа модификатора, допуск базы и источника; **PUBLIC EXACT** — все заявленные свойства одного показанного предмета есть в авторской публикации или сохранённом импорте; **STAT-COMPATIBLE** — допустимые слоты и источники, но exact item ещё не найден; **MARKET** — только точный идентифицированный лот с датой и лигой; **HOLD** — недостающий уровень подтверждения. Модель PoB или агрегат категории не заменяет игру, предмет либо лот.

## 1. Четыре аффикса M7 помещаются в два префикса и два суффикса

| Позиция | Что просит M7 | Источник / исключение |
|---|---|---|
| P1 | Prismatic 8–12% Elemental Damage, выбран 12 | обычный префикс; Emerald; группа ElementalDamagePercent |
| P2 | Lightless 4–8% Elemental Damage **и** 4–8% Magnitude, выбраны 8/8 | **один** гибрид Abyss, группа HybridAbyssModJewelElementalDamageAilmentMagnitude, с Preserved Cranium, не второй обычный Magnitude; два ролла, не доказано что коррелируют |
| S1 | Decrepifying 4–6% damaging ailments faster, выбран 6 | обычный суффикс Emerald/Sapphire, не обычный Ruby |
| S2 | of Delirium 40–60% эффект **префиксов**, выбран 60 | basic **Potent Liquid Ferocity**; его вариант в префиксе повышает суффиксы и здесь неверен; **Ancient** — для Time-Lost, не альтернатива |
| Quality | 20% Fire | Refined Xoph до конечной порчи; Xoph для кольца/амулета не подмена; эффект относится к тегам мода |
| Implicit | одна нужная коррупция | 5–10% Lightning / 3–7% Chaos / 4–6 STR подтверждены отдельно; M7 требует **3 верхних Lightning, 1 верхнюю Chaos, 3 верхние STR**. Нужная порча не гарантирована, одна не даёт остальные |

Дубликат текста Elemental Damage не означает дубликат mod-group: natural и hybrid занимают разные позиции в проверке правил. Точный тег допуска Lightless в закреплённом выгрузе — strjewel,intjewel,dexjewel, Emerald проверен по dexjewel; наличие других аффиксов на Diamond не позволяет автоматически переносить этот гибрид. 84 в M7 — ilvl заготовки, не минимальное требование четырёх аффиксов (min mod level 1). Drop level валюты и требуемый уровень персонажа отдельны. Ни дополнительные слоты Contempt, ни исторический перенос не нужны.

Гибрид имеет общий fire-tag на обе величины, ordinary Elemental тоже; Decrepifying и Prefix Effect такого тега не имеют. Не увеличивать скорость отдельно на 20% и не усиливать Ferocity его собственным эффектом. На готовом предмете сверять округление расширенным tooltip; не применять качество второй раз к уже показанным значениям. Теги, диапазоны, строки и SHA: Sources_Jewel_Groups.json. Игровые выгрузки: [Emerald](https://poe2db.tw/us/Emerald), [Potent Liquid Ferocity](https://poe2db.tw/us/Potent_Liquid_Ferocity), [Preserved Cranium](https://poe2db.tw/us/Preserved_Cranium), [Refined Xoph](https://poe2db.tw/us/Refined_Xophs_Catalyst).

## 2. Условный граф крафта, не гарантия результата

1. **Базовая цель:** отдельный чистый Rare Emerald с Prismatic, Acrimonious, Decrepifying по нужным роллам; четвёртый мод не требуется. Это 2 обычных префикса + обычный суффикс без Cranium/Catalyst/Ferocity/Vaal. Если нашлись Prismatic + Decrepifying на blue Emerald, [Sinistral Coronation](https://pathofmuffins.com/currency/omen-of-sinistral-coronation) + Regal ограничит третий мод префиксом, но не гарантирует Acrimonious; это отдельная дешёвая попытка на запасной вещи. Сравнивать 12/12/6 и умеренные роллы, необязательно покупать максимум. Проверять Lightning/Chaos после каждой замены, не переносить снятый implicit. Если для капов нужен +1 максимум огня, натуральный Ruby с of the Phoenix и восстановлением заменяет целый камень, не добавляется поверх него.
2. **Условный Ferocity:** взять отдельный Rare Emerald 1P (Prismatic) / 2S (Decrepifying + расходный суффикс) с открытым префиксом. Potent Liquid Ferocity должен убрать именно расходный суффикс и выдать **суффикс** Prefix Effect, оставив 1P/2S. Документация подтверждает случайное снятие и два типа, но не обещает сторону, 25%/50% или допуск любой заготовки. Неверный вариант или потеря полезного аффикса — неуспех. Этот порядок не подставляет дорогое раскрытие Lightless под последующий случайный Ferocity.
3. Открытый P + Preserved Cranium; [Sinistral Necromancy](https://poe2db.tw/us/Omen_of_Sinistral_Necromancy) ограничивает **сторону**, не имя или roll. Выбрать нужный Lightless в Well of Souls. [Abyssal Echoes](https://poe2db.tw/us/Omen_of_Abyssal_Echoes) даёт один повтор списка вариантов без гарантии нужного. [Omen of Light](https://poe2db.tw/us/Omen_of_Light) + Annul может убрать именно desecrated и дать начать новую попытку. Не добавлять вторую desecration при уже существующей. Точный путь с Ferocity и Lightless **не испытан в клиенте**. [Опыт игрока на Sapphire](https://www.reddit.com/r/PathOfExile2/comments/1wwfrjy/learned_how_to_craft_insane_jewels_this_league/) показывает общий механизм Ferocity+desecrated+Vaal на другой базе, не точные Emerald 1.0 или их шансы.
4. Качество Refined Xoph на подходящий неиспорченный результат. Vaal последним только на дубликате, если приемлема потеря вещи: сохранение всех явных модов и нужный максимальный implicit не гарантированы. Семь идеальных M7 остаются STAT-COMPATIBLE / exact cooccurrence HOLD; не объявлять гарантированными и не масштабировать платный эксперимент, пока одна замена не оказалась практичной.

## 3. Witness и оставшиеся узкие места

- **Against the Darkness**: [оригинал Lexd](https://www.poebuilds.cc/poe2/build/gk1DrbP_MYw) показывает **один** Small Time-Lost Diamond с точной парой M7 (+4% extra Fire и +1% максимум Fire, обе для Notables). [Fyba](https://www.fyba.app/poe2/builds/gk1drbp-myw) обновлено Dec21, но авторский исходник датирован Oct14. Это точный исторический witness совместимых нынешних строк, не свежий CoW-лот. Патч 1.0 менял Spirit, не эту пару. [Volta](https://www.poebuilds.cc/poe2/build/jeVywZ8VDXw) показывает другой Small: те же 4% Fire и +2% Chaos на small, а не max fire.
- **Heart of the Well**: 2P (15% Fire as extra, +1 max all ele) / 2S (+1 max Fire, 12% Life regen) — четыре группы из отдельного источника Heart; Refined 20 отдельное требование. [У KallTorak](https://www.poebuilds.cc/poe2/build/dmd2z8hM5Ig) пара Fire+max all вместе, но без нужных max Fire+regen. [У Lexd](https://www.poebuilds.cc/poe2/build/gk1DrbP_MYw) точная пара 15% Fire +1 max Fire на одном камне с другими роллами. Не склеивать два камня в один. Heart получает четыре собственных выбора раскрытием, а не четырьмя Cranium на обычном rare.
- **Pale Sovereign’s Demand**: Lesser/Moderate/Greater — разные категории одного предмета. [У Volta](https://www.poebuilds.cc/poe2/build/jeVywZ8VDXw) два Molten одновременно, но Moderate Ruination, не Scorching. Kall даёт другой Lesser Wasting / Moderate Initiative / Greater Molten. Старый журнал v2.9 упоминает дорогой точный лот; исходный актуальный лот повторно не прочитан и не включён как нынешняя доступность. Не переносить цену агрегата. Количество Fire-тегов пересчитывать в своей сборке.
- **Megalomaniac**: Lasting Trauma / Burnout / Fast Acting Toxins по отдельности найдены в допустимых нодах; corrupted random drop, не crafting table. Точный тройной witness не найден. В .xml не объединять несколько лотов. Запасной путь: реальные ноды дерева и обычный jewel вместо редкого тройного.
- **Voices**: 2/3/4 — значения одного семейства, Limited to 1; Simulacrum drop уже corrupted, нет ручного 2→3→4. Не ставить unique в Sinister; не оставлять 4 jewel nodes при замене на 2. Архивные exact CoW подтверждают 2. [Внешний обзор Dec21](https://note.com/poe2note/n/nb28d28c8f312?hl=en) сообщил ноль увиденных 4 и только три 3, но это не доказательство отсутствия дропа и не котировка. [Агрегатор с явной строкой 2](https://poecaddy.com/economy/conquerors-of-wraeclast/unique-jewels/voices) нельзя переносить на 4. Практический вариант без Voices предпочтительнее по воспроизводимости; даже 2 сокета не равны «дешевле 200D». Приватные builds/profile endpoints poe.ninja согласно [документации](https://poe.ninja/docs/api) не использовались, Trade2 не перезапрашивался.

## 4. Отделить цену расходников от цены вещи

Официальная закрытая сводка Conquerors of Wraeclast 21.12.2026 15:00 UTC, 26,960674c/D. Срез и формула: Closed_Exchange_Jewels.csv и craft_evidence.py. Одна попытка Cranium+Sinistral = 0,407D, с Ferocity и Vaal без качества = 1,857D. Для семи **по одной** это 13,002D и 21 280 Gold известных расписаний, без Gold Vaal/баз/иных операций. 20 единиц Refined Xoph на каждый дали бы 31,571D; это **чувствительность числа единиц**, не доказательство расхода 20 на предмет. Echo 2,334D; один сохранный цикл через Light+Annul+Cranium+Sinistral = 14,783D. Нет честной гарантированной или средней итоговой цены без точных цен заготовок, весов, roll-распределения и шанса нужной порчи.

## 5. Воспроизведение

witnesses.py принимает XML MP_S_M7, оригинальный архив Kall L97 и отдельный каталог. Предметы взяты по отображаемым строкам публичных исходников, сочетание **на нашем персонаже** синтетическое. Одна замена оставляет остальные части M7 неизменными; даже лучший такой A/B не доказывает доступность 4 Voices, остальных Emerald или оружия. PoB запускается в двух закреплённых версиях (neutral Pinnacle L83); рынок и реальные проверки клиента независимы.

### Парные результаты и конструктивный вывод

Полная таблица Witness_Native_AB.csv помечает версию каждого прогона и дополнительные HOLD. Смена защиты при одинаковых расходуемых Ward/Mana/ES проверена отдельно без блока по Physical. На одном только условном базовом комплекте M7:

| Перестановка | Corrected active | Dry Phys | EHP | HP/с | Капы |
|---|---:|---:|---:|---:|---:|
| Lexd exact AtD вместо текстовой M7-версии |814 859|12 537|60 917|317,1|90/90/90/75|
| Volta AtD (Fire/Chaos вместо Fire/max Fire) |814 859|12 066|55 055|317,1|88/88/88/75|
| Kall Dec19 Heart без компенсации |813 255|12 298|57 838|289,3|89/89/89/75|
| Kall Dec19 Heart + Lexd Glyph Hope в слоте исходного STR Emerald |742 179|12 495|60 713|302,4|90/90/90/75|
| Kall Dec19 Heart + Lexd Luminous Flame в том же слоте |**752 139**|12 495|60 713|311,6|90/90/90/75|
| Volta Pale, Moderate Ruination вместо Scorching |777 960|12 298|57 838|317,1|89/89/89/75|
| Kall Heart и Pale, без компенсаций |767 014|11 842|52 528|289,3|87/87/87/75|

+1 cap Fire, компенсирующий падение cap, не исправляет обычное Lightning: Volta AtD + два Volta Ruby восстановили Fire и Cold 90, но фактический Lightning остался 78; одновременно потеряны два важных corrupted Lightning implicit. Поэтому выбирать удаляемые камни по **утрачиваемому** свойству, не просто по урону, и не читать этот конструктор как полностью приобретаемую сборку. Для Kall+Glyph приоритетен слот 16878 (id24, STR implicit), а не Lightning/Chaos. Это пример замены exact Heart quad, не закрытие остальных HOLD.

Новый верхний witnessed pair: **752 139 corrected / 642 192 native** у Kall Heart + Lexd Luminous Flame; против M7 −7,70%, цель защиты сохранена и 750k пересечены. Luminous показывает 10% regen в оригинале; ordinary Ruby of Regeneration даёт 6–9%, поэтому 10% не объявляется натуральным роллом. Оно не нужно как условие для functional Ruby − Glyph с 6% уже держал 302,4 HP/с. Состояние второго движка — в CSV, остальные предметы M7 не заменены.
