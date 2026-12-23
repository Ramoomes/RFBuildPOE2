"""Cross the long-burn protection and Withering Presence without counting an imaginary hit."""
from pathlib import Path
import sys,re,itertools,xml.etree.ElementTree as E
P=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/kitava-v22')
O=P/'root/Engine/Cadence_Replay';O.mkdir(exist_ok=True)
G=(P/'engine-live/src/Data/Gems.lua').read_text()
def gem(n):
 for mi,x in re.findall(r'\["(Metadata/Items/Gems/[^"]+)"\] = \{\n(.*?)\n\t\},',G,re.S):
  kv=dict(re.findall(r'\b(name|grantedEffectId|variantId) = "([^"]+)"',x))
  if kv.get('name')==n:
   return dict(nameSpec=n,gemId=mi,skillId=kv['grantedEffectId'],variantId=kv['variantId'],level='1',quality='0',enabled='true')
 raise KeyError(n)
for n in ('Cross_cloakcompact_left_30_all_observed','Cross_cloakcompact_left_60_drop_life_observed','Cross_cloakcompact_left_60_drop_life_perfect-model','Cross_compact_left_60_drop_life_perfect-model'):
 p=P/f'root/Engine/Cross_Replay/{n}.xml'
 for widen in (False,True):
  r=E.parse(p).getroot()
  if widen:
   s=r.find('Skills/SkillSet/Skill/Gem[@nameSpec="Concentrated Area"]');assert s is not None
   s.attrib.clear();s.attrib.update(gem('Magnified Area II'))
  for q in ('Withering Presence',):assert r.find(f'Skills/SkillSet/Skill/Gem[@nameSpec="{q}"]') is not None
  label='WideLong' if widen else 'Compact'
  out=O/f'{label}_{n}.xml';out.write_bytes(E.tostring(r,encoding='utf-8',xml_declaration=True))
