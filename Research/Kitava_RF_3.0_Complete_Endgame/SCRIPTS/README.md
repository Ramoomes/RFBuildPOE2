Linux, Python 3.11+, git clone PathOfBuildingCommunity/PathOfBuilding-PoE2 v0.28.0 (e149e23), LuaJIT 2.1 make, starwing/luautf8 gcc -O2 -shared -fPIC -I/path/jit/src lutf8lib.c -o /path/pob/src/lua-utf8.so. Удалить начальные строки #@ в HeadlessWrapper.lua и Launch.lua. Не менять формулы. Запуск из каталога 3.0.
export T=/abs/Kitava_RF_2.3_Global_Tree POBSRC=/abs/pob/src JIT=/abs/jit/src/luajit
mkdir -p tests out POB DATA
cp "$T"/POB/{base,Best83,Best86,FBFast}.xml tests/
python SCRIPTS/build.py B
JOB=scan bash SCRIPTS/run </dev/null
bash SCRIPTS/batch
python SCRIPTS/report.py
Пропуски узлов при старте движка проверять по фактическому alloc. Команды выполняются без доступа к игровому аккаунту. profiles.zip в ветке содержит актуальные пары. Прежний Global_Tree лежит рядом с папкой исследования.

C/D. python SCRIPTS/aura.py && python SCRIPTS/options.py && bash SCRIPTS/batch && python SCRIPTS/report.py
Сокращения кодов находятся в aura.py. SpiritReserved у движка ограничен объёмом Spirit. Нужный резерв = Spirit − SpiritUnreserved, включая отрицательный остаток. Варианты с ok=False служат для отсечения.

E–H. Извлечь nodes.json из Kitava_RF_23_Work_C.zip и задать export NODES=/абсолютный/путь/nodes.json. Из каталога версии выполнить после B/C/D
```bash
for module in route final helm extra update; do python SCRIPTS/$module.py; done
bash SCRIPTS/batch
python SCRIPTS/report.py
python SCRIPTS/data.py
python SCRIPTS/trade.py
python SCRIPTS/independent.py --sample
```
Уровни и редкости предметов в контрольных вариантах моделируются по данным 2.3. Для получения 3.0 нужны оригиналы Global Tree и Work_C из соседнего каталога GitHub. Для чтения, импорта и сравнения готового комплекта повторная сборка не требуется.

Сборка планировщика после генерации данных требует Pandoc и Python. Выполни `python SCRIPTS/html.py`. Для повторной упаковки выполни `python SCRIPTS/package.py`. Результаты исходных запусков в DATA/native.zip можно извлечь в корень версии с сохранением каталога out/. В таком случае заново запускать PoB для просмотра JSON не требуется.

Проверка промежуточных маршрутов — `python SCRIPTS/verify_routes.py` после подготовки переменных, профилей и out/. Для сборки с нуля получи из GitHub исходные архивы. Для хранения исходных JSON запусти в корне версии `zip -9 DATA/native.zip out/*.json` перед упаковкой.

Автономные входные файлы 2.3 включены в SOURCES/inputs23.zip. Вместо поиска исходников по соседним каталогам перед выполнением команд укажи локальные пути
```bash
unzip -q SOURCES/inputs23.zip -d inputs23
export T="$PWD/inputs23"
export NODES="$T/nodes.json"
```
Движок и LuaJIT устанавливаются отдельно. Для проверки графа и повторных импортов из сохранённых JSON без установки движка достаточно извлечь inputs23 и DATA/native.zip и выполнить `python SCRIPTS/verify_routes.py`. При работе из ветки предварительно распаковать profiles.zip. Флаг --sample требует движок.
