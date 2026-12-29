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
