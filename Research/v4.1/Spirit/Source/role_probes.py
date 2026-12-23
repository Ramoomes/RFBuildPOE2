# Native A/B: same q0 T/W gear, only alternate presence or observed map curse links.
import sys,pathlib,xml.etree.ElementTree as E
src,out=map(pathlib.Path,sys.argv[1:3]);out.mkdir(exist_ok=True)
for L in (60,65,75):
 for label in ('KallLinks','PresenceSwap'):
  x=E.parse(src/f'S{L}_{"Darea" if label=="KallLinks" else "OP"}.xml');ss=x.find('Skills/SkillSet')
  if label=='KallLinks':
   g=next(z for z in ss.findall('Skill') if z.get('label')=='v41 curse');g.find('Gem').set('level','14');g.findall('Gem')[1].set('level','14')
   E.SubElement(g,'Gem',dict(nameSpec='Hex Bloom',gemId='Metadata/Items/Gems/SkillGemHexBloomSupport',variantId='HexBloomSupport',skillId='SupportHexBloomPlayer',enabled='true',quality='0',level='1'))
  else:ss.remove(next(z for z in ss.findall('Skill') if z.get('label')=='Withering Presence'))
  x.write(out/f'S{L}_{label}.xml',encoding='utf-8',xml_declaration=True)
