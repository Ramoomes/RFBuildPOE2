На рабочем компьютере, где уже есть открытые PoB Stable/Dev и LuaJIT из v4.0, используйте отдельную исследовательскую папку (не папку установки игры). Пример структуры: v41-base/archive = распакованный v4.0, v41-base/repo = исследовательская ветка, v41-base/engines/{stable,dev,luajit}, v41-base/engines/lua-utf8.so, v41-radiance = этот каталог. Альтернативный корень для run.sh: V41_ROOT. Подготовка движка и нативного хоста описана в Research/v4.0/ENVIRONMENT.md. Здесь только локальные вычисления.
```sh
V="$PWD/v41-radiance"; E="$PWD/v41-base/engines"; S="$PWD/v41-base/repo/Research/v4.0/Source"
bash "$V/run.sh" stable MODEL 65 catalog /dev/null > "$V/catalog.log"
python "$V/plans.py"; python "$V/synergy.py"; python "$V/finalists.py"
for l in $(seq 45 5 90); do bash "$V/run.sh" stable MODEL "$l" "$V/plan$l.txt" "$V/l$l.tsv"; done
export KITAVA_LUAJIT="$E/luajit/src/luajit" KITAVA_LUAUTF8="$E/lua-utf8.so"
for e in stable dev; do
 bash "$V/run.sh" "$e" MODEL 65 "$V/synergy.txt" "$V/synergy_$e.tsv"
 bash "$S/pob_native.sh" "$E/$e" "$V/replay.lua" "$V"/Candidates/*.xml > "$V/replay_$e.log"
done
python "$V/tables.py"
```

Чтобы заполнить NATIVE + tooltip отдельно для каждой строки таблиц Socket_Progressions.csv и Numeric_Extrema.csv, после tables.py:
```sh
python "$V/shortlist.py"
for l in $(seq 45 5 90); do bash "$V/run.sh" stable NATIVE "$l" "$V/short$l.txt" "$V/ns$l.tsv"; done
python "$V/shortlist.py" merge
```
