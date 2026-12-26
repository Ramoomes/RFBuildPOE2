# Kitava RF 2.1 · Gloom Explosion

Дополнение к 2.0, 26.12.2026. Сравнение на одинаковых настройках без готовых стаков Withered. Ниже сохранена техническая информация из GLOOM_RU.md и COMPARISON.csv; первичные файлы в архиве.

## Механика
[Palm of the Dreamer](https://poe2db.tw/us/Palm_of_the_Dreamer) даёт [Dreaming Gloom Shrine](https://poe2db.tw/us/Dreaming_Gloom_Shrine). unique_closed_fist_shrine_chaos в [Gloom Shrine](https://poe2db.tw/us/Gloom_Shrine) задаёт 100% шанс при твоём убийстве и базовый chaos damage 25% максимальной жизни погибшего монстра по соседним целям. Требования добить ударом нет. Радиус взрыва не измерен; это не гарантированная четверть HP соседней редкой цели. Взрыв после первого убийства не ускоряет первый Ignite; на одиночном боссе без прислужников эффекта нет.
Простая замена оружия в 04 дала 19854 DPS и -37 свободного Spirit с Rabbit Idol; в 11 — 41199 DPS и 84 холода. Нужна согласованная замена, а не отдельная покупка.

| Профиль | DPS | м | HP | HP/с | Броня | Блок | Огонь | Хаос | EHP |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 04 | 29174.65 | 3.5 | 2327 | 314.7 | 6627 | 49 | 78 | 74 | 19822.87 |
| 14_GLOOM_78 | 28487.16 | 3 | 2495 | 318.1 | 6627 | 49 | 77 | 75 | 21105.94 |
| 14A_GLOOM_78_ALT | 28487.16 | 3 | 2495 | 318.1 | 6627 | 49 | 77 | 75 | 21105.94 |
| 14B_GLOOM_78_WIDE | 27492.99 | 3.3 | 2495 | 318.1 | 6627 | 49 | 77 | 75 | 21105.94 |
| 14C_GLOOM_78_RUBY | 27732.78 | 3 | 2471 | 295.9 | 6627 | 49 | 77 | 75 | 20911.58 |
| 11 | 57953.14 | 3.5 | 2653 | 495.1 | 7096 | 54 | 88 | 74 | 34810.26 |
| 15_GLOOM_99 | 56030.75 | 3.1 | 2821 | 474.9 | 7096 | 54 | 87 | 75 | 36113.8 |
| 15A_GLOOM_99_89 | 57706.58 | 3.1 | 2809 | 483.9 | 6510 | 52 | 89 | 75 | 34391.72 |
| 15B_GLOOM_99_FIRE | 55305.78 | 3 | 2821 | 474.9 | 7096 | 54 | 87 | 75 | 36113.8 |

На L78 холод и молния 75%, L99 равны огню. Все семь профилей 163 Spirit, занято 150, свободно 13. Радиус Radiance, не взрыва. DPS только Ignite.

## Сборка из 04
1. Оставить нагрудник, шлем, ботинки, пояс, Candlemaker с Puhuarte, Blackflame, щит Chernobog's Pillar, Hypnotic Medallion +48 Spirit. В 14 Burnout сохраняется. Сохранять вещи для отката.
2. Palm of the Dreamer с гнездом и [Rabbit Idol](https://poe2db.tw/us/Rabbit_Idol). Модель +10 all attributes и Impurity 16. В лиге 1.0 на Palm 100% reduced Spirit; местная прибавка 15% Idol в PoB даёт 15 Spirit. Без Idol недостаёт 2; сверить в игре.
3. Выключить Time of Need, Vitality II → I. Резерв: Blasphemy+Despair 55, Withering Presence 30, Overwhelming Presence 30, Cannibalism I 15, Vitality I 20. Purity of Fire уходит; включить встроенную Impurity, проверить резисты. Теряем автоматическое снятие недугов/проклятий Time of Need (в EHP не отражено).
4. Radiance: [Fire Attunement](https://poe2db.tw/us/Fire_Attunement) вместо Magnified Area II; Searing Flame III, Ignite III, Swift Affliction II, Fire Mastery. 15/15A вместо Fire Attunement — [Dialla's Desire](https://poe2db.tw/us/Diallas_Desire).
5. Редкий Breach Ring вместо Cracklecreep: 38% Fire Damage до 40% Xoph's quality (53% после), +120 HP, 15% Light Radius +20% Mana Regeneration, 30% cold res, 15 HP/s. Это моделируемая цель, не найденный лот. Теряем spread; 2.2 отдельно возвращает Cracklecreep.
6. L78 Ruby в 7960 заменить на [Megalomaniac](https://poe2db.tw/us/Megalomaniac) с [Lay Siege](https://poe2db.tw/us/Lay_Siege), +49% increased Damage при 49% блока. Остальные notable в модели Master Fletching и Clever Construction без пользы для Radiance, не обязательно искать эти.
7. 14A: Megalomaniac Burnout, амулет Lay Siege (Concentrated Liquid Fear, Liquid Envy, Concentrated Liquid Fear), если Burnout ещё не нанесён. Один notable не складывается дважды. Оценка компонентов 28,31c против 131,46c для Burnout; цена самого самоцвета не подтверждена.

## Остальные варианты
14B: Chakra of Sight вместо Lay Siege, 3,3 м, иммунитет к Blind. 14C: более доступный Ruby Ring, +100 HP, 35% Fire Damage до 20% Xoph's (42% после), 15% Light Radius с mana, 25% cold, 20 fire до качества на базе; без плоской regen.
15: из 11, Against the Darkness в 7960, Ruby в 57242 заменить Megalomaniac Lay Siege, пояс +3 max fire остаётся. 87% всех стихий и 75% chaos. 15B — Fire Attunement вместо Dialla's Desire. На промежуточных уровнях нет второго сокета на стандартном маршруте.
15A: без Megalomaniac, пятый сокет Ruby (+1 max fire, 10% Ignite Magnitude, 10% Fire Damage, 7% Life Regen Rate); снять 64819, 33402, 11329, 28950, 19873; добавить 43461 → 25990 → 25753 → 14205 → 19598. -2 п.п. блока, -586 брони, броня против огня 4825→3450; запас молнии всего 2 п.п. Вариант 15 лучше сохраняет броню.
Explosive Impact исключён: 5% chance, 10% max HP, требуется Burning; Blackflame переводит Ignite в chaos, условие не подтверждено. Не использовать поддержку отложенного подрыва трупов. Rise of Phoenix лишает бонусов щита; Rupture the Soul/Zealous Inquisition/Katla — иные восхождения/механики.

## Экономика и доказательность
По отчёту автора 7 XML повторно загружены в PoB 0.28.0 HeadlessWrapper, проверены дерево, требования, 5 поддержек, характеристики и резервы. Текущий помощник независимо проверил декодирование кодов, не повторял расчётный движок. Не моделируются поток взрывов и реальная зачистка. Цена лотов не подтверждена. В обсуждении 26.12 рыночные оценки Palm 40,5–43,4 Divine (не подтверждённые предложения); пересчитать позднее. Не отказываться от архитектуры только из-за стоимости, не переходить сейчас без валюты и проверки.
