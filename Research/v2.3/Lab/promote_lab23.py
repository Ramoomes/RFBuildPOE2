#!/usr/bin/env python3
import base64,sys,zlib,shutil
from pathlib import Path
p=Path(sys.argv[1]); f=p/'Finalists';f.mkdir(exist_ok=True);(f/'Planner').mkdir(exist_ok=True)
for src,n in {
'Duration_Replay/T001_Y001_eternal_ignite.xml':'D_Wide_FastEternal',
'Duration_Replay/T017_Y005_eternal_ignite.xml':'G_Compact_FastEternal',
'Duration_Tree_Replay/M009_Y001_topbf_eternal_swapspeed2_slowburn.xml':'D_Wide_Long_SlowBurn',
'Duration_Tree_Replay/M023_Y005_topbf_eternal_swapspeed2_slowburn.xml':'G_Compact_Long_SlowBurn',
'Automation_Replay/BOSS_Y005_Long_Flameblast_s5_standard.xml':'I_Compact_Flameblast5',
'Automation_Replay/BOSS_Y005_Long_Flameblast_s10_power.xml':'I_Compact_Flameblast10',
'Automation_Replay/BOSS_Y005_Long_Firestorm.xml':'I_Compact_Firestorm',
'Automation_Replay/BOSS_Y005_Long_FrostflameNova.xml':'I_Compact_FrostflameNova',
'Manual_Curse_Replay/BOSS_M009_Manual_Despair.xml':'I_Wide_Manual_Despair',
'Manual_Curse_Replay/BOSS_M023_Manual_Despair.xml':'I_Long_Manual_Despair',
'Conditional_Replay/CURSE_Y017_wither.xml':'H_Conditional_Peak_Curse',
'Conditional_Replay/CURSE_Y001_Long_wither.xml':'H_Conditional_Wide_Curse',
'Conditional_Replay/CURSE_Y005_SlowBurn_wither.xml':'H_Conditional_Long_Curse',
}.items():
 raw=(p/src).read_bytes(); (f/(n+'.xml')).write_bytes(raw)
 (f/(n+'.txt')).write_bytes(base64.urlsafe_b64encode(zlib.compress(raw,9))+b'\n')
