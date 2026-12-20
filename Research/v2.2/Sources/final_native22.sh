#!/usr/bin/env bash
set -euo pipefail
cd "$1"
a=(deliver/Presets/v2.2/{D_Flow_90,D_FireTravel_90,D_Cloak_Wide,E_Gloam_30,E_Gloam_60,H_Converted_Physical,H_Crit_Hybrid,I_Capped_Compact,I_Ceiling_6_Perfect}.xml)
for e in engine-live engine-stable-latest engine-dev engine; do
 case "$e" in engine-live) label=CurrentDev;; engine-stable-latest) label=CurrentStable;; engine-dev) label=PinnedDev;; engine) label=OldStable;; esac
 KITAVA_POB_SOURCE="$e" python tools/pob.py root/Engine/bench22.lua neutral "${a[@]}" > "root/Engine/Finalists_${label}.log" 2>&1
done
