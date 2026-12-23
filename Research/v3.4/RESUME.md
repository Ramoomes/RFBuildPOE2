# Возобновление
1. Подтверждённая рабочая ветка `research/kitava-rf-v2.4`. Не менять main/Live/REC. `History/Kitava_RF_v3.3_full.zip` сохраняет предыдущие исследования целиком. Не запускать поиск 1M без нового входа.
2. Источник карточек Human Edition находится в приватном ZIP: `Human_Edition/cards.json`. Генератор запускается с точной v3.3, пустой выходной папкой и JSON:
   ```text
   python -B Research/v3.4/Source/build_human.py Kitava_RF_v3.3_full.zip новый-каталог Human_Edition/cards.json
   ```
3. Перед следующей редакцией сверить [стандарт описаний](../../PLANNER_STYLE_STANDARD.md), проверки v3.4 и выводы [MASTER PLAN](../MasterPlan/BLOCKERS.md). Для согласования новой игровой палитры или длины попросить только фактический пример, не менять дерево и механику ради оформления.
