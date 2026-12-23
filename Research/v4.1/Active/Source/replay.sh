#!/usr/bin/env bash
set -euo pipefail
# KITAVA_REPO, KITAVA_BASE, KITAVA_LUAJIT, KITAVA_LUAUTF8 as in run.sh; E is directory with pinned stable and dev; WORK must be outside installed templates.
: "${WORK:?Set an empty work directory}"; : "${E:?Set directory containing stable and dev}"; S="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$WORK/evidence" "$WORK/fixtures" "$WORK/fixtures_confirm"
python "$S/candle.py" "$KITAVA_BASE" "$WORK/fixtures"
mapfile -t xs < <(find "$KITAVA_BASE/PoB_Practical" -regextype posix-extended -regex '.*Adaptive-L0(45|50|55|60|65|70|75|80|85|90)\.xml'|sort)
env KITAVA_ENGINE="$E/stable" bash "$S/run.sh" "${xs[@]}" "$WORK"/fixtures/*.xml >"$WORK/evidence/stable.log"
env ACTIVE_CONFIRM=1 KITAVA_ENGINE="$E/dev" bash "$S/run.sh" "${xs[@]}" "$WORK"/fixtures/*.xml >"$WORK/evidence/dev.log"
function srcfile() { find "$KITAVA_BASE/PoB_Practical" -name "Kitava-Adaptive-L$1.xml"; }
env ACTIVE_WIDE=1 KITAVA_ENGINE="$E/stable" bash "$S/run.sh" "$(srcfile 045)" "$(srcfile 065)" "$(srcfile 085)" >"$WORK/evidence/wide.log"
env ACTIVE_COMBOS=1 KITAVA_ENGINE="$E/stable" bash "$S/run.sh" "$(srcfile 065)" >"$WORK/evidence/combos.log"
env ACTIVE_ALL=1 KITAVA_ENGINE="$E/stable" bash "$S/run.sh" "$(srcfile 065)" "$WORK/fixtures/Kitava-Adaptive-L065-Candle.xml" >"$WORK/evidence/singles.log"
python "$S/patches.py" "$KITAVA_BASE" "$WORK"
for engine in stable dev;do bash "$KITAVA_REPO/Research/v4.0/Source/pob_native.sh" "$E/$engine" "$S/verify.lua" "$WORK"/fixtures_confirm/*.xml >"$WORK/evidence/verify_$engine.log";done
python "$S/summarise.py" "$WORK/evidence" "$WORK/Results"
