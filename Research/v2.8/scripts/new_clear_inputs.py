#!/usr/bin/env python3
"""Normalize traceable matched neutral controls, excluding conditional and illegal runs."""
import csv,sys
from pathlib import Path
jewels,primary,prior,out=sys.argv[1:]
J={x['case']:x for x in csv.DictReader(open(jewels))}
P={x['id']:x for x in csv.DictReader(open(primary)) if x['stacks']=='0' and x['condition'].startswith('neutral')}
B={x['id']:x for x in csv.DictReader(open(prior))}
seeds=['SixP_LONG_DnFerSL_o2n6','SixP_Fine_FnELong_o2n5q60','DeepWidth28_2_2_triple','Mega28_reach_reg25_5x6_DnFerSREGEN_4_VTHtK','Width28_2_2_triple','W_DnFerWalk_all']
selected=[]
for n in seeds:
 q=J.get(n)
 if q is None: print('missing',n);continue
 selected.append([n,q['light_active'],q['duration'],q['corrected_radius'],q['move'],q['native_active'],q['ehp'],q['depleted_phys'],q['regen'],'{}','v2.8 lab hold'])
for n in ('V28_PEAK_Neutral','V28_LONG_Neutral','V28_Deep_widequick_reg25_gs2','V28_Deep_room_reg25_gs2'):
 q=P[n]
 selected.append([n,q['light_corrected_active'],q['duration_s'],q['radius_m'],q['speed_factor'],q['native_active_while_ignited'],q['EHP'],q['maxhit_phys_depleted'],q['regeneration'],'{}','v2.8 lab hold'])
for n in ('F00','Width27','TX_fast_fast','TX_long_long','J_deep_fast_1_4_0','J_bal_fast_1_4_0'):
 q=B[n]; move=1.175 if n=='Width27' else 1.25 if n.startswith('TX') else 1.269
 selected.append([n,q['Light_active'],q['duration'],q['radius'],move,q['native_dev'],q['EHP'],q['Phys_drained'],q['regen'],q['mechanics'],'v2.7 historical control'])
with open(out,'w',newline='') as f:
 w=csv.writer(f);w.writerow(['id','Light_active','duration','radius','move','native','EHP','Phys_drained','regen','mechanics','scope']);w.writerows(selected)
print('selected',len(selected))
