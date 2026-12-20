from pathlib import Path
import xml.etree.ElementTree as E
import sys
src, out = map(Path,sys.argv[1:3])
for i in (0,7,9,11):
 for curse_level in (15,18,20):
  for height in (False, True):
   x=E.parse(src); attr=x.find('.//AttributeOverride')
   st=attr.get('strNodes').split(',');it=attr.get('intNodes').split(',')
   attr.set('strNodes',','.join(st[i:]));attr.set('intNodes',','.join(it+st[:i]))
   for g in x.findall('Skills/SkillSet/Skill'):
    m=g.find('Gem')
    if m.get('nameSpec')=='Despair':
     m.set('level',str(curse_level))
     if height:
      E.SubElement(g,'Gem',nameSpec='Heightened Curse',skillId='SupportCurseEffectPlayer',variantId='CurseEffectSupport',gemId='Metadata/Items/Gems/SupportGemHeightenedCurse',level='1',quality='0',enabled='true')
    elif m.get('nameSpec')=='Withering Presence' and i>=7:
     m.set('level','20');m.set('quality','20')
   x.write(out/f'PeakCurse_S{i:02}_L{curse_level}_{height:d}.xml',encoding='utf-8',xml_declaration=True)
