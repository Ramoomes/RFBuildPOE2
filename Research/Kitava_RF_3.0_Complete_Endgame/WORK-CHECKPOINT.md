# Kitava RF 3.0 • 29.12.2026 • A
PoE 2 1.0 / Conquerors of Wraeclast, точный патч уточняется. PoB Community PoE2 v0.28.0. HEAD до A b0eb91fc50b610ea0dcdd4b99d9f78b1bbe867f5.
Ветка research/kitava-rf-3.0. Архивы ../Kitava_RF_2.3 проверены CRC, см. SHA256SUMS. Распаковать Global_Tree.zip, читать START_HERE.md и EVIDENCE/ENGINE/README.md, запустить bash run для base. Исходный код импорта в SOURCES/L83.txt. Профили Best83, FBBudget, FBFast, FBBoss, Sac99 в POB архива. 2.0 и Ideas/Gloom_Explosion в main. Успешен пробный запуск base. Неизвестны текущие очки, цены Palm, тайминги. Продолжить по PLAN.md с B, не дублировать глобальный поиск. Последний коммит самой точки смотреть через git log -1 -- WORK-CHECKPOINT.md.

## B · Native controls and Radiance screen · 29.12.2026 · перед этим подтверждён 3d53439a454fd9842417f3ecfb79570f734f27c1
Скрипты в SCRIPTS, запуск см. README.md там. 658 одиночных проб, 172 включены движком. Old85 условно добавлены 33397 и 64819. Ref85 = Best83 +5088 и 49537. Free85 = Fire Mastery вместо Eternal Flame II, 37136 против 32042 при 3,5 м, потеря длительности 4,97 → 1,86 с, нужна проверка убийств за проход. Fast 92807 за 1,66 с. Дальше C — резерв, поддержка, проверка Lineage. XML и коды в profiles.zip, DATA/comparison.csv. Точный L85 и рынок не подтверждены.

## C · Spirit breakpoints, aura levels and support tradeoffs · 29.12.2026 · перед этим подтверждён 5c30679b5fc92293aaa4306e8aaaf230d5b09f1e
См. AURA_OPTIMIZATION.md. 145/148 с Cannibalism II либо Time of Need. 147 STR, 126 INT. Подготовлены испытания оружия, далее D. Рынок пока показал проверку Cloudflare, цену Palm не подставлять.

## D · Palm, Sacred Flame, Ashcaller and historical PoB originals · 29.12.2026 · перед этим подтверждён 511cc77d5e55f2b066c3b369599de9b7efc6fc20
PALM_OF_THE_DREAMER.md и WEAPON_COMPARISON.md, в SOURCES/history теперь также исходники 2.0–2.2. Новые XML в profiles.zip — кандидаты, расчёты E и независимая проверка ещё идут. Запустить python SCRIPTS/route.py и python SCRIPTS/final.py перед batch, затем report.py. В ранних черновиках зачарования смещались индексы ModRange. Исправлено перед финальными профилями. Продолжить E–H.

## E · Progression to 100, matched stress tests and helmet branches · 29.12.2026 · предыдущая точка 3ec0a7f7405251682017769f25b23ea1d72b9271
Свежий контекст L85 из main 921b6696 подтверждает два шлема, старое дерево и нагрудник, XML нет. 86 пар XML/код с повторным расчётом, 549 испытаний плюс 658 поддержек. См. DATA/independent.md. Далее F торговые фильтры, G гайд, H финальная проверка. PoE 2 1.0.1, PoB v0.28.0.

## F · Instant Buyout searches and dated offer evidence · 29.12.2026 · предыдущая точка 1b52b4d283ab83be14799a5ef3a0e631e40645e0
44 запроса проверены декодированием URL. В DATA/offers.csv сохранена выборка 2.3. Нет live-цены Palm. Дальше G/H.

## G · Offline planner, checkpoint routes and raw PoB results · 29.12.2026 · предыдущая точка 80a43a72ef7d0cc57c678ec818c0846af138ffb3
Kitava_RF_3.0.html содержит 43 комплекта, оба кода каждого комплекта и расчёт смены числа вставок. В DATA/native.zip 635 JSON. Проверены 425 перестроек по графу, отдельные прогоны движка не приписываются промежуточным точкам. Проверить итоговый HTML, ZIP, оригиналы на GitHub и индексы в H.
