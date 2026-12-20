#!/usr/bin/env bash
set -euo pipefail
cd "$1"
R=deliver/Research/v2.2
mkdir -p "$R"/{Engine,Ascendancy,Gear,Automation,Sources,Guide,Market}
install -m 644 root/Nonstandard_RU.md root/Decision_Category_RU.md "$R/"
install -m 644 root/Engine/{Upstream.md,Model_Caveats.md,Affix_Matrix_RU.md,Base_Tag_Groups.csv,Affix_All_POE2_027.csv.gz,Affix_Radiance_Screen.csv.gz,Analytical_Validated_Rows.csv,Pareto_numeric_not_cost.csv,Cadence_Inputs.csv,Native_Comparison.csv,Blood_Comparison.csv} "$R/Engine/"
install -m 644 root/Guide/{README.md,Native_Campaign.csv} "$R/Guide/"
install -m 644 root/Market/{README.md,Exchange_13UTC.csv,Trade_Receipt.txt,Exchange_Receipt.txt,GGG_13UTC_selected.json} "$R/Market/"
install -m 644 root/{affixes22.lua,affix_csv22.py,assemble22.py,blood22.py,cadence_final22.py,cross22.py,extra_exports22.sh,final_native22.sh,import22.lua,make_owner.py,map_native22.lua,market22.py,package22.py,promote22.json,qa22.lua,quality_summary22.py,ring22.py,stage22.sh,standalone22.lua,stress22.py,summarize22.py,uptime22.py,wither22.lua} tools/pob.py "$R/Sources/"
install -m 644 root/Engine/bench22.lua "$R/Sources/endgame_bench22.lua"
install -m 644 root/Guide/bench22.lua "$R/Sources/campaign_bench22.lua"
install -m 644 ascend/Topology_Counts.csv ascend/All_Smith_Nodes.csv ascend/Legal_Allocations_0_to_8.csv.gz ascend/Overcap_Generic_90.csv ascend/Official_tree_excerpt.json "$R/Ascendancy/"
for n in ascend/*.md ascend/*Summary*.csv ascend/*summary*.csv ascend/*Frontier*.csv; do [ ! -f "$n" ] || install -m 644 "$n" "$R/Ascendancy/"; done
for n in gear/Delivery/*; do if [ -f "$n" ]; then install -m 644 "$n" "$R/Gear/"; fi; done
for n in auto/*.md auto/*.csv auto/Finalists/*.xml auto/Finalists/*Import.txt auto/KaomSupports/*DualElemental.xml; do if [ -f "$n" ]; then install -m 644 "$n" "$R/Automation/"; fi; done
# Full native, raw market and actual replay inputs, excluding failed duplicate and engine binaries.
tar -cJf "$R/Evidence_Replays_and_Native_Logs.tar.xz" --exclude='__pycache__' --exclude='*Smoke*' --exclude='*quick.jsonl' \
 root/Engine root/Guide root/Market/currency_13UTC.json gear/xml gear/logs gear/*.py gear/*.lua gear/*.json ascend/*json* ascend/*.lua ascend/*.py ascend/Replay auto/*.log auto/*.py auto/*.lua auto/repro.sh auto/Fixtures auto/KaomSupports
