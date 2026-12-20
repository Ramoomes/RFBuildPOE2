"""Proof candidates: 5- or 6-socket weapon recipes never inferred from calculation.
Geometry is mostly held constant and phases compare exact same fixtures."""
from pathlib import Path
import xml.etree.ElementTree as E,sys,itertools,json,csv,re
P=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/kitava-v22');O=P/'root/Engine/Ring_Replay'; O.mkdir(exist_ok=True,parents=True)
S=P/'root/Engine/Pressure_Replay'
def item(r,slot):
 q=r.find(f'Items/ItemSet/Slot[@name="{slot}"]')
 return r.find(f'Items/Item[@id="{q.get("itemId")}"]')
gems=(P/'engine-live/src/Data/Gems.lua').read_text()
def gem(n):
 for mi,x in re.findall(r'\["(Metadata/Items/Gems/[^"]+)"\] = \{\n(.*?)\n\t\},',gems,re.S):
  kv=dict(re.findall(r'\b(name|grantedEffectId|variantId) = "([^"]+)"',x))
  if kv.get('name')==n:
   return dict(nameSpec=n,gemId=mi,skillId=kv['grantedEffectId'],variantId=kv['variantId'],level='1',quality='0',enabled='true')
 raise KeyError(n)
master=E.parse(P/'prior/Research/v2.1/Optimizer/Finalists/E0031.xml').getroot()
data=[];i=0
for arch,ring,weapon,val,support in itertools.product(('Flow','Crit','FireTravel','Straps'),('left','right'),('observed-base','6perfect-modeled'),(30,60),('Scouring Flame','Searing Flame III')):
 if val==30 and (weapon!='observed-base' or support!='Scouring Flame'):continue
 if support=='Searing Flame III' and arch not in ('Flow','FireTravel'):continue
 if arch=='Straps' and (val==30 or weapon!='observed-base'):continue
 q=S/f'{arch}_Cap90_Blood_{ring}.xml'
 r=E.parse(q).getroot()
 e=item(r,'Ring 1')
 assert '\nImplicits: 1\n' in e.text and '\nCorrupted\n' not in e.text
 u=e.text.splitlines();at=u.index('Implicits: 1')
 u[at]='Implicits: 2';u.insert(at+2,f'{{corrupted}}{{tags:damage}}{val}% increased Damage');u.append('Corrupted')
 e.text='\n'.join(u)+'\n'
 if weapon=='6perfect-modeled':
  it=item(r,'Weapon 1');it.text=item(master,'Weapon 1').text
 if support=='Searing Flame III':
  gg=r.find('Skills/SkillSet/Skill/Gem[@nameSpec="Scouring Flame"]');assert gg is not None
  gg.attrib.clear();gg.attrib.update(gem(support))
 i+=1;label=f'K22R{i:03d}'
 (O/f'{label}.xml').write_bytes(E.tostring(r,encoding='utf-8',xml_declaration=True))
 data.append([label,arch,ring,weapon,val,support,str(q.relative_to(P))])
with (O/'Manifest.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['ID','ascendancy','beltBloodmarkedRing','weapon','ringCorruptionPercent','support','source']);w.writerows(data)
print(i,'unique')
