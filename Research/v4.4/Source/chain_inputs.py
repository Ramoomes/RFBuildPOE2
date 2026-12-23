"""Exact v4.3 practical gear, one support exchanged, no edits to original."""
from pathlib import Path
import xml.etree.ElementTree as E,shutil,hashlib,csv
base=Path('v44-base/archive/PoB');out=Path('v44-integration/Chain/Inputs');out.mkdir(parents=True,exist_ok=True)
rows=[]
for l in (45,55,65,75,90):
 p=base/f'Kitava-v43-L{l:03}.xml'
 shutil.copy2(p,out/f'L{l:03}_BASE.xml')
 tree=E.parse(p);s=tree.getroot().find('.//Skills/SkillSet/Skill[@label="Radiance"]')
 for g in s.findall('Gem')[1:]:
  n=g.get('nameSpec')
  if not (n.startswith('Eternal Flame') or n.startswith('Magnified Area')):continue
  tree=E.parse(p);group=tree.getroot().find('.//Skills/SkillSet/Skill[@label="Radiance"]')
  gem=next(x for x in group.findall('Gem') if x.get('nameSpec')==n)
  gem.attrib.update(nameSpec='Fiery Death',skillId='SupportFieryDeathPlayer',gemId='Metadata/Items/Gems/SkillGemFieryDeathSupport',variantId='FieryDeathSupport',note='Исследовательский контроль T2; после смерти, не DPS первого Ignite.')
  q=out/f'L{l:03}_FD_{"long" if n.startswith("Eternal") else "wide"}.xml'
  tree.write(q,encoding='utf-8',xml_declaration=True)
  rows.append({'file':q.name,'replaces':n,'base_sha':hashlib.sha256(p.read_bytes()).hexdigest(),'sha':hashlib.sha256(q.read_bytes()).hexdigest()})
with open(out.parent/'Inputs.csv','w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
