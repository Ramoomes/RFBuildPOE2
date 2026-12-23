#!/usr/bin/env python3
"""Combine independently checked global jewel crafts in actual allocated and Tabula item sockets."""
from pathlib import Path
import itertools,hashlib,json,sys
from xml.etree import ElementTree as E
root,out,hypo=map(Path,sys.argv[1:]);out.mkdir(exist_ok=True,parents=True)
src=root/'legal_fixtures'
a=E.parse(src/'T_EQA_all.xml').getroot();b=E.parse(src/'T_EQA_tabula.xml').getroot()
e=E.parse(src/'T_EP_all.xml').getroot();f=E.parse(src/'T_EP_tabula.xml').getroot()
def item(t,i):return t.find(f'Items/Item[@id="{i}"]')
node_ids=[i for i in [19,22,23,24,30,31] if item(a,i) is not None]
tab_ids=[int(s.get('itemId')) for s in a.findall('Items/ItemSet/Slot') if 'Body Armour Jewel Socket' in (s.get('name') or '')]
assert len(set(node_ids)&set(tab_ids))==0 and len(tab_ids)==6
rows=[]
for a1,b1 in itertools.product(['base','fast','long'],repeat=2):
 for hypothetical in (False,True):
  q=E.parse(src/'T00.xml').getroot()
  for i in node_ids:
   if a1!='base':item(q,i).text=item(a if a1=='fast' else e,i).text
  for i in tab_ids:
   if b1!='base':item(q,i).text=item(b if b1=='fast' else f,i).text
  if hypothetical:
   donor=E.parse(hypo).getroot();item(q,6).text=item(donor,6).text
  id=f'TX_{a1}_{b1}'+('_hypo' if hypothetical else '')
  for p in ['Tree/Spec','Items/ItemSet','Skills/SkillSet','Config/ConfigSet']:q.find(p).set('title','Kitava RF Lab '+id)
  z=out/(id+'.xml');z.write_bytes(E.tostring(q));rows.append(dict(id=id,allocated_jewels=node_ids,socketed_item_jewels=tab_ids,first=a1,second=b1,unverified_exact_amulet=hypothetical,sha256=hashlib.sha256(z.read_bytes()).hexdigest()))
(out/'manifest.json').write_text(json.dumps(rows,indent=2))
