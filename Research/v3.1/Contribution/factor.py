#!/usr/bin/env python3
"""Compose a frozen-config comparison lattice from two exact consenting PoB fixtures.
Hybrids are diagnostic, never acquireable claims. Tree/body dependency is kept as one factor.
"""
import argparse,copy,hashlib,itertools,json,re
from pathlib import Path
from xml.etree import ElementTree as E
p=argparse.ArgumentParser()
for a in ('budget','deep','out'):p.add_argument(a,type=Path)
a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
L,H=[E.parse(q).getroot() for q in (a.budget,a.deep)]
F=('tree_body_jewels','weapon_stack','amulet','helmet','ring_pair','support_architecture','guard_gear')
slots={'tree_body_jewels':['Body Armour'],'weapon_stack':['Weapon 1'],'amulet':['Amulet'],'helmet':['Helmet'],'ring_pair':['Ring 1','Ring 2'],'guard_gear':['Boots','Gloves','Belt','Weapon 2','Charm 1']}
rows=[]
def top(x):return x.find('Items/ItemSet')
def item(x,i):return x.find(f'Items/Item[@id="{i}"]')
def slot(x,k):return top(x).find(f'Slot[@name="{k}"]')
def ensure(x,k):
 s=slot(x,k)
 if s is None:s=E.SubElement(top(x),'Slot',{'name':k,'itemId':'0','active':'true'})
 return s
def swap_slot(dest,src,k):
 s=slot(src,k)
 if s is None or s.get('itemId') in ('0',None):
  ensure(dest,k).set('itemId','0');return
 did='d'+s.get('itemId')
 # The two exact inputs use matching item IDs 1..13; keep item-source continuation valid.
 i=s.get('itemId');new=copy.deepcopy(item(src,i))
 if new is None:return
 old=item(dest,i);tar=dest.find('Items')
 if old is not None:tar.remove(old)
 tar.insert(0,new)
 target=ensure(dest,k)
 target.attrib.clear();target.attrib.update(s.attrib)
def swap_tree(dst,src):
 tree=dst.find('Tree');dst.remove(tree);dst.append(copy.deepcopy(src.find('Tree')))
 it=dst.find('Items')
 for socket in src.findall('./Tree/Spec/Sockets/Socket'):
  ii=socket.get('itemId');e=item(src,ii);pre=item(dst,ii)
  if pre is not None:it.remove(pre)
  it.insert(0,copy.deepcopy(e))
 # For Dev ignored socket entries do not survive the strict checks.
def swap_skills(dst,src):
 e=dst.find('Skills');dst.remove(e);dst.append(copy.deepcopy(src.find('Skills')))
 for k in ('mainSocketGroup','mainSocketGroupCalcs','mainSkillIndex','mainSkillIndexCalcs'):
  if src.find('Build').get(k):dst.find('Build').set(k,src.find('Build').get(k))
def strip_weapon_runes(dst):
 i=slot(dst,'Weapon 1').get('itemId')
 itm=item(dst,i);vec=itm.text.strip().splitlines()
 new=[];count=0;original=int(next(s.split(':')[1] for s in vec if s.startswith('Implicits:')))
 for s in vec:
  if s.startswith('Rune:'):continue
  if s.startswith('{enchant}{rune}'):count+=1;continue
  new.append(s)
 new=[f'Implicits: {original-count}' if s.startswith('Implicits:') else s for s in new]
 itm.text='\n'+'\n'.join(new)+'\n'
def construct(mask,tag,drop_slot=None,jewel=None,runes=False,body=False):
  # Full high uses the exact existing config; the native harness normalizes all numeric conditions.
  x=copy.deepcopy(H if mask==127 else L)
  if mask!=127:
   for j,k in enumerate(F):
    if (mask>>j)&1:
     if k=='tree_body_jewels':swap_tree(x,H)
     if k=='support_architecture':swap_skills(x,H)
     for s in slots.get(k,[]):swap_slot(x,H,s)
  if drop_slot:swap_slot(x,L,drop_slot)
  if body:swap_slot(x,L,'Body Armour')
  if jewel is not None:
   for m in x.findall('Tree/Spec/Sockets'):
    for node in list(m):
     if str(jewel)==node.get('nodeId') or jewel=='all':m.remove(node)
  if runes:strip_weapon_runes(x)
  # Flags from the exact known anchors are audited; config does not invent privileges or supplies.
  conf=x.find('Config/ConfigSet')
  keep=re.compile(r'^questAct ')
  for e in list(conf):
   if not keep.search(e.get('name','')):conf.remove(e)
  for key,val,typ in [('enemyLevel','83','number'),('enemySizePreset','Medium','string'),('enemyIsBoss','Pinnacle','string'),('resistancePenalty','-60','number'),('multiplierWitheredStackCount','0','number')]:
   E.SubElement(conf,'Input',name=key,**{typ:val})
  # Armour slot is tied to ascendancy path; wrong Body is a deliberately rejected leaf.
  meta=x.find('Notes')
  if meta is None:meta=E.SubElement(x,'Notes')
  meta.text='Kitava RF v3.1 diagnostic hybrid, never equipment or trade instructions. Source A/B selected by mask.'
  path=a.out/(tag+'.xml');E.indent(x);E.ElementTree(x).write(path,encoding='utf-8',xml_declaration=True)
  rows.append({'id':tag,'mask':mask,'deep_factors':[k for j,k in enumerate(F) if mask>>j&1],'body_wrong_control':body,'leaf_off':drop_slot,'jewel_removed':jewel,'runes_removed':runes,'sha256':sha(path)})
for m in range(128):construct(m,f'F31_{m:03}')
for s in ['Boots','Gloves','Belt','Weapon 2','Ring 1','Ring 2']:
 construct(127,'Leaf31_'+s.replace(' ','').lower(),drop_slot=s)
construct(127,'Leaf31_norunes',runes=True)
construct(127,'Leaf31_nojewels',jewel='all')
construct(127,'Leaf31_wrongbody',body=True)
for z in H.findall('Tree/Spec/Sockets/Socket'):construct(127,'Leaf31_jewel_'+z.get('nodeId'),jewel=z.get('nodeId'))
(a.out/'manifest.json').write_text(json.dumps({'factors':F,'budget_sha256':sha(a.budget),'deep_sha256':sha(a.deep),'rows':rows},indent=2)+'\n')
print(len(rows))
