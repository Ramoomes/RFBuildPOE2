# Воспроизведение лестницы v3.4
Скрипты работают над копиями и ничего не меняют в архивах или игровом прогрессе.
- Из входного v3.3 (точка пользователя) собрать таблицу и сравнительные записи. Исторический v3.1 архив сохранён в истории v3.2. Если он не распакован, извлечь только нужный вложенный ZIP из каталога History.
- Сохраните XML из нового контроля только как отдельные временные fixtures; они не заменяют 45 игровых профилей. Связка TST — двуручная без щита; все другие активные параметры закреплены внутри одного shell. Сравнение двух L75 Adaptive не считается одинаковым деревом и намеренно не входит в таблицу однослотовых дельт.
- Пины PoB Community — Stable fe64d19f40608af7595d4a737441c7651aa33e2f и Dev 4ca8cb203a5220c38c9be970bf7124c62391b790; переносимый Python/LuaJIT host и native.lua находятся в Research/v3.2/Architectures/Source. Подробнее о рантайме в материнском REPRODUCE. Код движка должен соответствовать pinned revision в Weapon_Transition_Proof.json.
- Достаточные команды (shell, относительные пути иллюстративны):

```bash
python -B ladder.py --v33 Kitava_RF_v3.3_full.zip --v31 Kitava_RF_v3.1_full.zip --out Output
python -B transition.py --v33 Kitava_RF_v3.3_full.zip --v31 Kitava_RF_v3.1_full.zip --out Fixtures
KITAVA_POB_SOURCE=/path/to/stable python -B /path/to/host/pob.py /path/to/native.lua "$PWD"/Fixtures/*.xml > stable.log
KITAVA_POB_SOURCE=/path/to/dev python -B /path/to/host/pob.py /path/to/native.lua "$PWD"/Fixtures/*.xml > dev.log
python -B comparisons.py --v33 Kitava_RF_v3.3_full.zip --v31 Kitava_RF_v3.1_full.zip \
  --fixtures Fixtures --stable stable.log --dev dev.log --out Output
```

Не принимать неполный лог за результат, даже если первые строки совпадают. В файлах Native/Matched можно независимо отличить требования атрибутов, нативный active, модель после Light, защитные показатели и замены на одном корпусе. Внешний рынок и игровой клиент не входят в эту проверку.
