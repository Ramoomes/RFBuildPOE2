#!/usr/bin/env python3
"""Fix game-text requirements of campaign skills independently of PoB stale generic projections.
Also add tested Act III route rows; path to Public/Skills.csv is input, not a historical write target.
"""
import csv,sys
from pathlib import Path
source,target=map(Path,sys.argv[1:3])
LV=[0,0,3,6,10,14,18,22,26,31,36,41,46,52,58,64,66,72,78,84,90]
INT=[0,4,9,14,21,28,35,41,48,57,65,74,82,92,103,113,116,126,137,147,157]
TONSTR=[0,0,0,0,0,0,0,0,38,45,51,58,64,72,80,88,91,98,106,114,122]
TONINT=[0,0,0,0,0,0,0,0,17,19,22,24,26,29,32,35,36,39,42,45,48]
sources={"Time of Need":"https://poe2db.tw/us/Time_of_Need","Withering Presence":"https://poe2db.tw/us/Withering_Presence","Ember Fusillade":"https://poe2db.tw/us/Ember_Fusillade","Orb of Storms":"https://poe2db.tw/us/Orb_of_Storms","Frost Bomb":"https://poe2db.tw/us/Frost_Bomb"}
def fix(r):
 n=r['skill_en']; v=r['suggested_gem_level']
 if n not in sources or not v or not v.isdigit():return
 k=int(v)
 if not 1<=k<=20:return
 r['min_character_level_for_suggested_level']=LV[k]
 r['gem_min_Str']=TONSTR[k] if n=='Time of Need' else 0
 r['gem_min_Dex']=0
 r['gem_min_Int']=TONINT[k] if n=='Time of Need' else INT[k]
 if n in ('Time of Need','Withering Presence'):r['additional_spirit']=30
def new_profile(stage,after):
 a=[]
 def row(name,typ,**kw):
  d={k:'' for k in fields}; d.update(stage=stage,skill_en=name,skill_type=typ,verified_compatibility='True',**kw);fix(d);a.append(d)
 def support(n,parent,order,tier,plus='STR',note=''):
  row(n,'Support',parent_skill=parent,slot_order=order,Uncut_Support_level=tier,suggested_gem_level='1',effective_native_level=1,min_character_level_for_suggested_level=0,global_support_budget_increment='+5 '+plus,additional_spirit=0,area_drop_gate={1:4,2:16,3:33,4:45,5:55}[tier],obtain_replace_or_using_note=note)
 row('Radiance','Item',suggested_gem_level='19',effective_native_level=19,additional_spirit=0,obtain_replace_or_using_note='Source: Radiant Grief. Item skill, not cut from Uncut; listed L19 item roll, gear requires character level 16.')
 support('Ignite II' if after else 'Ignite I','Radiance',1,3 if after else 1,note='Application support; not a demonstrated chance in the live game.')
 support('Eternal Flame II' if after else 'Eternal Flame I','Radiance',2,3 if after else 1,note='Ignite duration. Keep the previous grade until the applicable Uncut Support tier is available.')
 row('Ember Fusillade','Skill',min_Uncut_Skill_Gem=5,suggested_gem_level='7',effective_native_level=7,area_drop_gate=23,additional_spirit=0,obtain_replace_or_using_note='L7 Uncut Skill for this tested L7 spell; manual boss hit, not additional automatic Ignite.')
 support('Controlled Destruction','Ember Fusillade',1,1,'INT','Manual spell, not Radiance.')
 support('Fire Attunement','Ember Fusillade',2,1,'STR','Manual spell, not Radiance.')
 row('Solar Orb','Item',suggested_gem_level='18',effective_native_level=18,additional_spirit=0,obtain_replace_or_using_note='Source: The Searing Touch, level 16 and 31 base Int; this roll grants item skill L18. One manual cast. Do not add overlapping competing Ignite.')
 support('Controlled Destruction','Solar Orb',1,1,'INT')
 support('Magnified Area I','Solar Orb',2,1,'INT')
 row('Time of Need','Spirit',min_Uncut_Spirit_Gem=8,suggested_gem_level='10' if after else '8',effective_native_level=10 if after else 8,area_drop_gate=37 if after else 27,obtain_replace_or_using_note='L10 from Act III Gemrot Skull; equip from character level 36.' if after else 'Uncut Spirit >=8; use a true L8 gem or wait for Act III quest L10 reward and its character requirement.')
 support('Cooldown Recovery I','Time of Need',1,3,'DEX','30% increased recovery rate lowers native blessing interval, reserves no extra Spirit. Not Radiance cadence.')
 if after:
  row('Withering Presence','Spirit',min_Uncut_Spirit_Gem=4,suggested_gem_level='4',effective_native_level=4,area_drop_gate=10,obtain_replace_or_using_note='Requires the second +30 Spirit; 1.74s interval before eligible enemies, no stacks forced in the profile.')
  support('Prolonged Duration I','Withering Presence',1,1,'STR','Extends debuff duration, does not speed up pulse.')
 return a
with source.open(newline='') as f:
 reader=csv.DictReader(f);fields=reader.fieldnames;rows=list(reader)
for r in rows:fix(r)
rows+=[*new_profile('Act3_TimeOfNeed_L35',False),*new_profile('Act3_TimeOfNeed_Withering_L40',True)]
assert all(int(r['gem_min_Int'])==17 for r in rows if r['skill_en']=='Time of Need' and r['suggested_gem_level']=='8')
assert all(int(r['gem_min_Int'])==41 for r in rows if r['skill_en']=='Withering Presence' and r['suggested_gem_level']=='7')
with target.open('w',newline='') as f:
 w=csv.DictWriter(f,fields);w.writeheader();w.writerows(rows)

