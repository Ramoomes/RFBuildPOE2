#!/usr/bin/env python3
import argparse,csv,json
from pathlib import Path
p=argparse.ArgumentParser(description='Inputs for isolated neutral crossing sensitivity')
p.add_argument('base',type=Path);p.add_argument('selected',nargs='+',type=Path);p.add_argument('--out',required=True,type=Path)
a=p.parse_args()
def files(ps):
 for p in ps:
  for l in p.read_text().splitlines():
   if l.startswith('REOPEN24\t'): yield json.loads(l.split('\t',1)[1])
keep={'V28_Deep_widequick_reg25_gs2','DeepWidth28_2_2_triple','Width28_2_2_triple','N28_PEAK_sixPerfect'}
def row(r,id,status,track='endgame_HOLD',chip=1):
 return dict(id=id,dps=r['light'],duration=r['duration'],radius=r['radius'],speed=r['move'],
             chip=chip,depleted=r['pools']['drained']['Physical'],regen=r['regen'],status=status,track=track)
entries={}
for r in files([a.base]):
 if r['id'] in keep:entries[r['id']]=row(r,r['id'],'historical neutral LAB/HOLD')
for r in files(a.selected):
 n=r['id']
 if r.get('characterLevel',0)<75:continue
 entries[n]=row(r,n,'neutral gear class explicit in selected native table',
              'rules_ordinary' if n.startswith(('Endgame_', 'Market_')) else 'endgame_HOLD')
 if n=='Deep_Observed_Pale_Tags':
  entries[n+'_Candle_Sensitivity']=row(r,n+'_Candle_Sensitivity','hypothetical x2 chip conditional; not live',chip=2.)
assert keep<=set(entries),(keep-set(entries))
with a.out.open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(next(iter(entries.values()))));w.writeheader();w.writerows(entries.values())
