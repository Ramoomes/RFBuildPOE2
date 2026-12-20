#!/usr/bin/env bash
set -euo pipefail
cd "$1"
d="$PWD/planner_bonus/v2.2_research";mkdir -p "$d"
KITAVA_POB_SOURCE=engine-live python tools/pob.py root/standalone22.lua "$d" \
 root/Engine/Cadence_Replay/WideLong_Cross_cloakcompact_left_60_drop_life_observed.xml \
 root/Engine/Cross_Replay/Cross_cloakcompact_left_60_drop_life_observed.xml \
 auto/KaomSupports/F_Solerai_Kaom_compact_actual_DualElemental.xml \
 gear/xml/U011.xml deliver/Presets/v2.2/{H_Converted_Physical,D_FireTravel_90}.xml > finalqa/Planner_extra.log 2>&1
