#!/usr/bin/env bash
set -euo pipefail
cd "$1"
dst="$PWD/planner_bonus/v2.2_research"
for e in engine-live engine-stable-latest; do
 KITAVA_POB_SOURCE="$e" python tools/pob.py root/Engine/bench22.lua neutral gear/xml/{W016,W023,W030,W037}.xml > "finalqa/Peak_$e.log" 2>&1
done
KITAVA_POB_SOURCE=engine-live python tools/pob.py root/standalone22.lua "$dst" gear/xml/{W016,W023,W030,W037}.xml > finalqa/Planner_peak.log 2>&1
