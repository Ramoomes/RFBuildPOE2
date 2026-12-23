#!/bin/bash
set -euo pipefail
cd "$1"
p=(gear/xml/{Y001,Y005,Y009,Y013,Y017}.xml)
for e in engine-live engine-stable-latest; do
 KITAVA_POB_SOURCE="$e" python tools/pob.py root/Engine/bench22.lua neutral "${p[@]}" > "finalqa/Convergence_$e.log" 2>&1
done
KITAVA_POB_SOURCE=engine-live python tools/pob.py root/standalone22.lua "$PWD/planner_bonus/v2.2_research" "${p[@]}" >finalqa/Planner_convergence.log 2>&1
