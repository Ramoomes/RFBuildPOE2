# Kitava RF v2.8: поправки к публичной прогрессии
Базовая кампания и REC v1.3 сохранены. Эта версия дополняет, а не заменяет все исторические импорты. Не пересобирайте рабочий персонаж только ради большего числа PoB.

| Отдельный пресет | Для чего | PoB | Планировщик |
|---|---|---|---|
| L16, предметы для зоны 15 | Оба кольца +12 Int вместо +13, ботинки +10% скорости вместо +15%. Урон 66,83 native / 76,38 Light и EHP не изменились | [Код](PoB/L016_AreaAffixes_v28.pob.txt) | [Файл](Planner/L016_AreaAffixes_v28.build) |
| Акт III, пример L35 | Time of Need 8 + Cooldown Recovery I; 30 Spirit, 117 Life каждые 7,16 с в PoB | [Код](PoB/Act3_TimeOfNeed_L35.pob.txt) | [Файл](Planner/Act3_TimeOfNeed_L35.build) |
| Акт III, пример L40 | Time of Need 10 + Cooldown Recovery I, Withering Presence 4 + Prolonged Duration I; 60 Spirit, 166 Life каждые 7,03 с в PoB | [Код](PoB/Act3_TimeOfNeed_Withering_L40.pob.txt) | [Файл](Planner/Act3_TimeOfNeed_Withering_L40.build) |
| L65, предметы для зоны 61 | Кольцо +28% Fire, щит +24% Block/+19% Chaos; около −0,63% active и −1,36% EHP против старого снимка | [Код](PoB/L065_AreaAffixes_v28.pob.txt) | [Файл](Planner/L065_AreaAffixes_v28.build) |

- **Уровни 35/40 — проверочные шаблоны, не требование ждать этого уровня.** Time of Need 8: Uncut Spirit 8+, персонаж 26, 38 Str/17 Int, 30 Spirit. L10: Uncut Spirit 10+, персонаж 36, 51 Str/22 Int, 30 Spirit. Cooldown Recovery I: Uncut Support III; II: IV. CDR сокращает период, а не увеличивает базовый размер лечения. Порог 30/60 Spirit проверяйте на самом персонаже.
- Если награда Игнагдука в Акте III не взята, Azak Bog даёт +30 Spirit и Uncut Spirit Gem L10; камень L10 можно хранить до подходящих атрибутов и уровня. Для короткой зачистки не считайте Wither уже набранным.
- «Для зоны» привязано к iLvl редких аффиксов. Уникальные вещи, доступ к нужному Uncut и прохождение квестов остаются отдельно; таблица не гарантирует SSF-дроп. В игре сначала резисты и соблюдение атрибутов, затем оптимизация Ignite/Flammability.
- Flammability для Radiance не равен «шанс 80%» в PoB. Не-hit вариант начинает накладывать Ignite при пороге 50%; реальная частота и величина каждого вклада не подтверждены. [Модель и проверка](../../Research/v2.8/Model_RU.md)
- Не переносите четыре префикса v2.6 или исторические технические предметы в торговую корзину. Каждый новый практический вариант нуждается в аудите полного пресета. [Аудит](../../Research/v2.8/Legality/LEGALITY.md)

[Экипировка](Gear.csv) · [Бюджет Spirit](Spirit.csv) · [Камни и атрибуты](../Skills.csv).
