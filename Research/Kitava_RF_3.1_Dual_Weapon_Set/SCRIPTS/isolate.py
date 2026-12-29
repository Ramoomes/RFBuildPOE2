# Remove the alternate hand and inactive groups, collapse the tree, and recalculate both sides as primary weapons.
from pathlib import Path
from xml.etree import ElementTree as E
from copy import deepcopy
def isolate(src,num):
 root=E.parse(src).getroot()
 sp=root.find('.//Spec');x=set(sp.get('nodes').split(','))
 for entry in list(sp):
  if entry.tag.startswith('WeaponSet'):
   if entry.tag!='WeaponSet'+str(num):x.difference_update(entry.get('nodes').split(','))
   sp.remove(entry)
 sp.set('nodes',','.join(sorted(x,key=int)))
 items=root.find('Items');items.set('weaponSet','1')
 iset=items.find('ItemSet');iset.set('weaponSet','1')
 for s in iset.findall('Slot'):
  if s.get('name')=='Weapon 1':s.set('itemId','51' if num==1 else '13')
  if 'Swap'in s.get('name'):s.set('itemId','0')
 for e in items.findall('Item'):
  if e.get('id')==('13'if num==1 else '51'):items.remove(e)
 groups=root.find('Skills/SkillSet');b=root.find('Build');skill=groups[int(b.get('mainSocketGroup'))-1]
 for g in list(groups):
  if g.get('set'+str(num))=='false':
   groups.remove(g);continue
  if g.get('slot','').endswith(' Swap'):g.set('slot',g.get('slot')[:-5])
  if g.get('slot','').startswith('Weapon'):
   g.set('set1','true');g.set('set2','false');g.set('set3','false')
  else:
   for j in '123':g.set('set'+j,'true')
 b.set('mainSocketGroup',str(list(groups).index(skill)+1))
 E.indent(root)
 return E.tostring(root,encoding='utf-8')
if __name__=='__main__':
 for src in Path('POB').glob('*.xml'):
  (Path('tests')/('iso_'+src.name)).write_bytes(isolate(src,1 if src.stem.endswith('_I') else 2))
 for k in ('Split85_II','RabV85_II','Switch_II','Split85_I','RabV85_I'):
  Path('tests/iso_'+k+'.xml').write_bytes(isolate('tests/'+k+'.xml',1 if k.endswith('_I') else 2))
