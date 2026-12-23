# Воспроизведение v4.0
Дата данных: 2026-12-23 UTC, лига **Conquerors of Wraeclast**, ветка игры 1.0.0c. Последний найденный публичный [1.0.0c Hotfix 5](https://pathofexile2.com/en/community/post/15409) не является чтением установленного клиента. Основные [1.0 правила](https://pathofexile2.com/community/post/683/comment/1831) и [1.0.0c](https://pathofexile2.com/en/community/post/12865) отдельно от игровой телеметрии.

- PoB v0.27.0 Stable `fe64d19f40608af7595d4a737441c7651aa33e2f`; Dev `e18d730c3521b3845ae0e251cbc07a4b3c8db9c7`. Dev включает исправление потери модификаторов Blazing Glare/Solerai при импорте персонажа [#2979](https://github.com/PathOfBuildingCommunity/PathOfBuilding-PoE2/pull/2979); импортный фикс не доказывает боевую механику.
- Старый Lupa 2.6 завершается на синтаксисе `+=` и `?.`. Не исправляйте формулы PoB, чтобы загрузить данные. Бинарь [LuaJIT из CI проекта](https://github.com/LuaJIT/LuaJIT/commit/2460b3ff93a1c955de3d62cfc825de7d68dc272e) собирается `make -j4`; [luautf8 0.1.7](https://github.com/starwing/luautf8/tree/0.1.7) через `gcc -O2 -fPIC -shared -I /path/to/LuaJIT/src -o lua-utf8.so lutf8lib.c`. Системная zlib доступна через FFI. Код GUI-адаптера не участвует в формулах и не меняет движок. Gzip не поддержан в этом узком адаптере; обычный zlib и XML поддержаны.
- Запуск из корня проверяемой копии; `POB` указывает на один полный закреплённый checkout, `KITAVA_LUAJIT` и `KITAVA_LUAUTF8` на собранные файлы.

```sh
export KITAVA_LUAJIT=/abs/LuaJIT/src/luajit KITAVA_LUAUTF8=/abs/lua-utf8.so
S=Research/v4.0/Source
bash "$S/pob_native.sh" "$POB" "$S/target_native.lua" \
  "$PWD/Research/v3.2/Architectures/Finalists/PoB/MP_F_M7.xml" \
  "$PWD/Research/v3.2/Architectures/Finalists/PoB/MP_S_M7.xml" \
  "$PWD/Research/v3.3/Builds/PoB/V33_P_0V_Glove.xml" \
  "$PWD/Research/v3.3/Builds/PoB/V33_P_0V_Decay_Protect_life.xml"
python -B "$S/contact_v4.py" Research/v3.2/Architectures/native_trials.csv /tmp/contact-v4.csv
python -B "$S/pareto_v4.py" Research/v3.2/Architectures/native_trials.csv /tmp/pareto-v4.csv
```

У контрольных XML снимаются условные настройки в памяти. Dry ищется бинарным поиском с явными Ward=0, ES=0, Mana=0. Для MODEL Light-поправка применяется один раз после исходного вывода и не сохраняется в авторские импорты. Ни защита PoB, ни статистические окна не являются тестом клиента.
