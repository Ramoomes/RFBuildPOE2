#!/usr/bin/env python3
from pathlib import Path
import xml.etree.ElementTree as E,sys
src,out=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
def make(s,boots,n):
 x=E.parse(src/f'DUSK_{s}.xml').getroot()
 def it(i):return x.find(f'Items/Item[@id="{i}"]')
 a=it(2);a.text=a.text.replace('Implicits: 1','Quality: 20\nSockets: '+('S' if boots==1 else 'S S')+'\nRune: Greater Glacial Rune\n'+('' if boots==1 else 'Rune: Perfect Body Rune\n')+'Implicits: '+('2' if boots==1 else '3')+'\n{enchant}{rune}+18% to Cold Resistance'+('' if boots==1 else '\n{enchant}{rune}+90 to maximum Life'))
 if boots==2:a.text+='Corrupted\n'
 for id in (30,31)[:n]:
  j=it(id)
  assert '+6 to Strength' in j.text
  j.text=j.text.replace('+6 to Strength','+10% to Cold Resistance')
 if s=='M000':
  g=it(3);g.text=g.text.replace('{fractured}49% increased Exposure Effect','{tags:life,resource}+159 to maximum Life')
 (out/f'NBT_{s}_{boots}_{n}.xml').write_bytes(E.tostring(x))
for n in [0,1,2]:
 for b in [1,2]:
  make('K115',b,n)
make('M000',1,0);make('M000',2,0)
