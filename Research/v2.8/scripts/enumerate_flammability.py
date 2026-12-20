#!/usr/bin/env python3
"""Pinned defensive inventory of direct Flammability mod text, not a list of validated combos."""
import argparse,csv,re
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('pob_src',type=Path);p.add_argument('csv',type=Path);a=p.parse_args()
root=a.pob_src
paths=[root/'Data'/n for n in ('ModItem.lua','ModItemExclusive.lua','ModJewel.lua')]
paths+=sorted((root/'Data/Uniques').glob('*.lua'))
paths+=[root/'TreeData/1_0/tree.lua']
def rows():
 for path in paths:
  mode='passive' if path.name=='tree.lua' else 'unique-template' if 'Uniques' in path.parts else 'affix'
  block='';n=0;next_title=False
  for i,line in enumerate(path.read_text().splitlines(),1):
   if mode=='passive':
    if re.match(r'^\t\t\[\d+\]=\{\s*$',line): n=int(re.search(r'\[(\d+)\]',line)[1])
    m=re.search(r'\bname="([^"]+)"',line)
    if m: block=f'{n}:{m[1]}'
   if mode=='unique-template':
    if next_title: block=line.strip();next_title=False
    if line.strip() in ('return {[[',']],[[','{[['):next_title=True
   if 'flammability magnitude' not in line.lower() or 'name=' in line: continue
   if mode=='affix':
    m=re.search(r'\["([^"]+)"\]\s*=',line)
    if m:block=m[1]
   text=re.search(r'["]([^"]*[Ff]lammability [Mm]agnitude[^"]*)["]',line)
   if text: text=text[1]
   else: text=line.strip().split('} ')[-1]
   yield [mode,path.relative_to(root).as_posix(),i,block,text]
with a.csv.open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['kind','pob_file','line','identity_hint','source_text']);w.writerows(rows())
