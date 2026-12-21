#!/usr/bin/env python3
"""Independent fixed-step 180 s post-mitigation stress calculation. Does not import mechanics.py."""
import csv,json,sys,math,hashlib
from pathlib import Path
D=Path(__file__).resolve().parent
src=Path(sys.argv[1]); profiles={x['id']:x for x in csv.DictReader((src/'Inputs_Pinnacle.csv').open())}; stress=list(csv.DictReader((src/'Protection_180s.csv').open()));errors=[]
for a in stress:
 p=profiles[a['id']];maximum=float(p['life']);life=maximum;mn=maximum;dead=None;net=float(p['regen'])-float(a['dot_HP_per_s_post'])
 step=int(a['period_s']);extra=int(a['extra_period_s']);first=int(a['first_hit_s'])
 for sec in range(1,181):
  if net<0 and life+net<=0: dead=sec-1+life/-net;life=0;mn=0;break
  life=min(maximum,life+net)
  if sec>=first and (sec-first)%step==0:life-=float(a['hit_post'])
  if sec%extra==0: life-=float(a['extra_hit_post'])
  if life<=0:dead=sec;life=0;mn=0;break
  mn=min(mn,life)
 if (a['alive_180s']=='True') != (dead is None):errors.append((a['id'],a['scenario'],'alive'))
 if dead is not None and abs(float(a['time_to_zero_s'])-dead)>0.00055:errors.append((a['id'],a['scenario'],'time_to_zero'))
 if abs(float(a['minimum_life'])-mn)>.0051 or abs(float(a['end_life'])-life)>.0051:errors.append((a['id'],a['scenario'],'life'))
out={'review':'Independent 1s integration; all scheduled inputs occur at integer seconds, exact within-step death','rows':len(stress),'profiles':len(profiles),'tolerances':'0.00055s / 0.0051 HP (CSV rounding)','differences':errors,'source_sha256':{f:hashlib.sha256((src/f).read_bytes()).hexdigest() for f in ['Inputs_Pinnacle.csv','Protection_180s.csv']},'limits':'post-mitigation MODEL only, not actual boss, guard, timing or live'}
(D/'Defense_Independent_Checks.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(out);assert not errors

