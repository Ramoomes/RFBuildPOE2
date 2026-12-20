# v2.5 · постоянная защита важнее стартовой
140 синтетических сценариев совпали в независимых запусках Stable/Dev: D018, F013, I011, I013 и I015. [Точные значения и режимы](Depletion_Series.csv). Сыгранная в клиенте серия не заявляется. Формулы основаны на нативных post-mitigation и reducePoolsByDamage, без блока/уклонения, фласок, убийств, регенерации Ward или recharge ES; только Life/Mana regen в паузах. Пустая Mana может восстановиться после первого попадания. Прямой DoT отдельно; сопротивление к ground не выводится из threshold попадания.

| 4k Phys каждые 0,35 с | Полные ES/Mana, Ward=0 | Стартовые ES/Mana=0, Ward=0 |
|---|---:|---:|
| D018 | 3 | 2 |
| F013 | 5 | 2 |
| I011 | 4 | 3 |
| I013 | 3 | 3 |
| I015 | 3 | 3 |

При смешанном 2k Phys +1k Fire +1k Chaos каждые 0,7 с D018 выдерживает 5/4, I011 6/4. При 8k раз в 1,2 с D018 и I011 выдерживают 1/1, F013 2/1. «Выдерживает» означает число полностью пережитых попаданий перед смертью, а не количество до смерти с дробной частью. Не переносить это преимущество на все типы атак. Условная защита спринта, stun и recovery-on-kill не засчитана в постоянный показатель.

**Не путать условный миллион и чистый.** I011 с нативным ручным Despair и заданными десятью Wither даёт около **1 018 098 Light active** (859 456 native), Ward=0 Phys 12 427, 46 546 EHP. Тот же I011 без Curse/Wither около 484 808 Light. В пределах ауры и при заданных 10 стаках около 843 567 Light. Это раздельные тесты; 10 стаков не возникают сразу, не гарантированы. Ни один из этих результатов не достигает миллиона чистого нейтрального Radiance с полной целевой защитой.

Later extension includes the quarantined L002 diagnostic and accepted tests L001/I046/I071/I085 with the same pressure inputs: 140 more cases per engine, see the same CSV. The initial I011 table remains a historical intermediate, not the best overall choice. Tested real shield alternatives: Chernobog's Pillar gives D018 532 740 active Light (+8,0%) but only 31 543 EHP, 9 223 Ward=0 Phys and 87/87/87/75; reject as a general upgrade. E009 loses active DPS when replacing Sunsplinter with stolen block-to-fire scaling (1,445M vs 1,757M), no useful technical peak. Phoenix swaps 51,5k → 33,2k EHP on D018 while regen rises 215,6 → 306,3; Saffell's no block makes the set more fragile. [Shield native A/B](Shield_A_B.csv).

The raw L002 row is **not a recommendation**. It is retained as a pre-audit negative control (see [quarantine](QUARANTINED.md)); use the separate Engine/Pressure.csv M000 row, calculated after physically removing the excess affix. Corrected M000 retains 12 703 Ward=0 and 10 125 depleted while achieving full caps.
