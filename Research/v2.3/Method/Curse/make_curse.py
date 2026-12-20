import sys
from pathlib import Path
import xml.etree.ElementTree as E
from copy import deepcopy
out=Path(sys.argv[1])
def group(*gems):
 x=E.Element('Skill',enabled='true',mainActiveSkill='1',set1='true',set2='true',set3='true')
 for nm,meta,id,l,q in gems:
  E.SubElement(x,'Gem',nameSpec=nm,gemId='Metadata/Items/Gems/SkillGem'+meta,skillId=id,variantId=meta,level=str(l),quality=str(q),enabled='true')
 return x
for src in sys.argv[2:]:
 src=Path(src);name=src.stem
 for mode in ('Manual09','Manual13','Aura09','Aura13','AuraWither09','AuraWither13','AuraWither09_Def','ManualWither13','ManualWither15','AuraWither15','AuraWither13_Vit1','AuraWither13_Vit2'):
  x=E.parse(src);s=x.find('Skills/SkillSet')
  for g in list(s):
   gn=g.find('Gem').get('nameSpec') if g.find('Gem') is not None else ''
   if gn in ('Despair','Blasphemy') or gn=='Withering Presence' and 'Wither' not in mode or gn=='Time of Need' and (mode.startswith('Aura') and not mode.endswith('Def')):
    s.remove(g)
  lev=15 if '15' in mode else 13 if '13' in mode else 9
  de=('Despair','Despair','DespairPlayer',lev,20)
  if mode.startswith('Aura'):s.append(group(('Blasphemy','Blasphemy','BlasphemyPlayer',8,20),de))
  else:s.append(group(de))
  if 'Vit' in mode:
   vit=s[-1]
   suffix='Two' if 'Vit2' in mode else ''
   tier='II' if suffix else 'I'
   E.SubElement(vit,'Gem',nameSpec='Vitality '+tier,skillId='SupportVitalityPlayer'+suffix,variantId='VitalitySupport'+suffix,gemId='Metadata/Items/Gems/SupportGemVitality'+suffix,level='1',quality='0',enabled='true')
  c=x.find('Config/ConfigSet');c[:] = [z for z in c if not any(k in z.get('name','').lower() for k in ['withere','blind','conditionenemy','ground'])]
  if 'Wither' in mode: E.SubElement(c,'Input',name='multiplierWitheredStackCount',number='10')
  x.write(out/(name+'_'+mode+'.xml'),encoding='utf-8',xml_declaration=True)
