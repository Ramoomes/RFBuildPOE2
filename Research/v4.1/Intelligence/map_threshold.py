"""PoB raw normal-monster reference table; not any one actual opponent."""
import re,pathlib,sys,csv
def tab(p): return list(map(int,re.search(r'monsterAilmentThresholdTable = \{ ([^}]+)',(pathlib.Path(p)/'Data/Misc.lua').read_text()).group(1).strip(' ,').split(', ')))
a,b=map(tab,sys.argv[1:3]);assert a==b
with open('First_maps_threshold.csv','w') as f:
 w=csv.writer(f);w.writerow(['Waystone_tier','unmodified_area_level','PoB_reference_EAT','threshold_map_roll_pct_illustrative','aura_gem15_q0_inside','threshold_modeled','relative_to_plain_T1','buildup_per_impulse_relative_to_plain_T1_same_base'])
 for tier in range(1,17):
  for m in [0,30,50,70]:
   for on in (0,1):
    level=64+tier; effective=a[level-1]*(1+m/100)*(1-.22*on);rel=effective/a[64]
    w.writerow([tier,level,a[level-1],m,on,round(effective,3),round(rel,6),round(1/rel,6)])
assert round(a[69]/a[68],2)==1.50
