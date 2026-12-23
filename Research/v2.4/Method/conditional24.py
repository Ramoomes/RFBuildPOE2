#!/usr/bin/env python3
"""Vary documented conditions without marking them as guaranteed or copying synthetic custom mods."""
from pathlib import Path
import sys, xml.etree.ElementTree as E,base64,zlib
base,template,out=map(Path,sys.argv[1:4]);out.mkdir(parents=True,exist_ok=True)
for name in (sys.argv[4:] or ["C002","C008","A022","A033","A044"]):
 f=base/(name+'.xml');src=E.parse(f).getroot()
 for mode in ('Manual','Aura'):
  original=E.parse(template/('T006_Capped_'+mode+'_10Wither.xml')).getroot()
  if mode=='Manual':
   # Restore exactly the required seven actual +5 passives from the proved template.
   srcattrs=src.find('.//AttributeOverride'); tp=original.find('.//AttributeOverride')
   preserve=(set(srcattrs.get('strNodes').split(',')) | set(srcattrs.get('intNodes').split(',')))!=(set(tp.get('strNodes').split(',')) | set(tp.get('intNodes').split(',')))
  for s in (0,1,3,5,8,10):
   x=E.parse(f).getroot(); old=original.find('Skills/SkillSet');new=x.find('Skills/SkillSet')
   for g in list(new)[1:]:new.remove(g)
   for g in list(old)[1:]:new.append(g)
   if mode=='Manual' and not preserve:x.find('.//AttributeOverride').attrib.update(tp.attrib)
   cfg=x.find('Config/ConfigSet')
   for i in list(cfg):
    if i.get('name')=='multiplierWitheredStackCount':cfg.remove(i)
   E.SubElement(cfg,'Input',name='multiplierWitheredStackCount',number=str(s))
   name2=f'{name}_{mode}_Wither{s:02}'
   raw=E.tostring(x,encoding='utf-8',xml_declaration=True)
   (out/(name2+'.xml')).write_bytes(raw)
   (out/(name2+'.pob.txt')).write_bytes(base64.urlsafe_b64encode(zlib.compress(raw,9)).rstrip(b'=')+b'\n')
