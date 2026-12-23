"""New 16→20 incremental bridge only. Keep two original earned Boons and exact PoB items unchanged; no user data. See GEM_STEPS_RU."""
import sys,xml.etree.ElementTree as X
from pathlib import Path
s=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(exist_ok=True,parents=True)
for k in [17,18,19,20]:
 for group,b,d in [('old',k-1,k-1),('B',k,k-1),('D',k-1,k),('both',k,k)]:
  if k in (18,20) and group=='both':continue # use previously frozen full-rank result
  x=X.parse(s); spec=x.find('Tree/Spec');nodes=spec.get('nodes').split(',')
  assert nodes.count('7753')==1 and '57906' not in nodes
  spec.set('nodes',','.join(nodes+['57906']))
  a=spec.find('Overrides/AttributeOverride');strs=a.get('strNodes').split(',');ints=a.get('intNodes').split(',')
  shift=2*(k-16);a.set('strNodes',','.join(strs[:-shift]));a.set('intNodes',','.join(ints+strs[-shift:]))
  for g in x.findall('.//Skills/SkillSet/Skill/Gem'):
   if g.get('nameSpec') in ('Blasphemy','Despair'):
    assert g.get('quality')=='20';g.set('level',str(b if g.get('nameSpec')=='Blasphemy' else d))
  x.write(out/f'BRIDGE_K{k}_{group}.xml',encoding='utf-8',xml_declaration=True)
