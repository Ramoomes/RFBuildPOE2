#!/usr/bin/env python3
from pathlib import Path
import xml.etree.ElementTree as E
import sys
a,b=map(Path,sys.argv[1:]);b.mkdir(exist_ok=True,parents=True)
drop={6689,24912,38876,44707,45599,51735,61490}
add={55596,8509,59061,28267,38615}
for pre in ['G000','G005']:
 for form in ['base','reserve','aegis']:
  x=E.parse(a/('R26'+pre+'.xml')).getroot();g=x.find('Items/Item[@id="3"]')
  if 'Corrupted\n' not in g.text:g.text=g.text.rstrip()+'\nCorrupted\n'
  if form!='base':
   s=x.find('Tree/Spec');old=set(map(int,s.get('nodes').split(',')));assert drop<=old and not old&add
   now=(old-drop)|add|({5728} if form=='aegis' else set());s.set('nodes',','.join(map(str,sorted(now))))
   s.find('Sockets/Socket[@nodeId="24912"]').set('nodeId','38615')
   c=s.find('Overrides/AttributeOverride')
   for k in ['strNodes','dexNodes','intNodes']:
    nodes=sorted(int(n) for n in c.get(k,'').split(',') if n and int(n) not in drop);c.set(k,','.join(map(str,nodes)))
   st=list(map(int,c.get('strNodes').split(',')));i=list(map(int,c.get('intNodes').split(',')))
   c.set('strNodes',','.join(map(str,st[2:])));c.set('intNodes',','.join(map(str,sorted(i+st[:2]))))
  for z in ('Tree/Spec','Config/ConfigSet','Skills/SkillSet','Items/ItemSet'):x.find(z).set('title',f'v2.7 {pre} Voices {form}')
  (b/f'V27_{pre}_{form}.xml').write_bytes(E.tostring(x))
