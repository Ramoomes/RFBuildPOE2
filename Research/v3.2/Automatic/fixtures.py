#!/usr/bin/env python3
from pathlib import Path
from xml.etree import ElementTree as E
import argparse,zipfile,re
p=argparse.ArgumentParser();p.add_argument('archive',type=Path);p.add_argument('engine',type=Path);p.add_argument('out',type=Path);a=p.parse_args()
a.out.mkdir(parents=True,exist_ok=True)
z=zipfile.ZipFile(a.archive)
g={}
for key,block in re.findall(r'\["(Metadata/Items/Gem[^"]+)"\] = \{\n(.*?)\n\t\},',(a.engine/'src/Data/Gems.lua').read_text(),re.S):
 d=dict(re.findall(r'\b(name|grantedEffectId|variantId) = "([^"]+)"',block)); 
 if 'name' in d and 'grantedEffectId' in d:g[d['name']]=dict(nameSpec=d['name'],gemId=key,skillId=d['grantedEffectId'],variantId=d['variantId'],level='1',quality='0',enabled='true',enableGlobal1='true',enableGlobal2='true')
profiles=[('R00',[]),('R01',['Energy Retention']),('R02',['Boundless Energy I']),('R03',['Boundless Energy II']),('R04',['Boundless Energy II','Energy Retention']),('R05',['Ember Fusillade']),('R06',['Ember Fusillade','Energy Retention'])]
for name,names in profiles:
 root=E.fromstring(z.read('Presets/v3.0/Deep_Bijou_FirestormStudy.xml')); group=root.find('.//Skill[@slot="Belt"]')
 for n in names:
  d=g[n].copy()
  if n=='Ember Fusillade':d['level']='15'
  E.SubElement(group,'Gem',d)
 root.find('Notes').text='LAB only: controlled meta trigger experiment, no actual charge event frequency is assumed.'
 (a.out/(name+'.xml')).write_bytes(E.tostring(root,encoding='utf-8',xml_declaration=True))

