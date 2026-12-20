"""Couple known crit protection, actual enhanced corrupted belt option, and Bloodmark. No in-game availability claim."""
import csv,sys,itertools,xml.etree.ElementTree as E
from pathlib import Path
P=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/kitava-v22'); O=P/'root/Engine/Pressure_Replay';O.mkdir(exist_ok=True,parents=True)
src=P/'prior/Research/v2.1/Optimizer/Finalists';out=[]
for frag,crit,change in itertools.product(('None','left','right'),('Flow','Crit','FireTravel','Straps'),(False,True)):
 q=crit+('_Cap90' if change else '_Cap89')+'_Blood_'+frag
 p=src/('E0027--Crit.xml' if crit=='Crit' else 'E0027.xml')
 if crit=='FireTravel':p=P/'ascend/Replay/B13_Fire_small.xml'
 if crit=='Straps':p=P/'ascend/Replay/B06_Straps.xml'
 if not p.exists():continue
 r=E.parse(p).getroot()
 n=r.find('Items/ItemSet/Slot[@name="Belt"]')
 t=r.find(f'Items/Item[@id="{n.get("itemId")}"]')
 if frag!='None':
  assert t.text.count('+35 to Strength')==1
  t.text=t.text.replace('{tags:attribute}+35 to Strength',f'{{tags:conquerors_vampire_mod}}20% increased bonuses gained from {frag} Equipped Ring')
 if change:
  assert t.text.count('{corrupted}+3% to Maximum Fire Resistance')==1
  t.text=t.text.replace('{corrupted}+3% to Maximum Fire Resistance','{corrupted}+4% to Maximum Fire Resistance')
  # Model resulting upgraded magic line. To actually craft, initial 6 explicit affixes + sacrifice a different prefix.
 (O/f'{q}.xml').write_bytes(E.tostring(r,encoding='utf-8',xml_declaration=True))
 out.append([q,frag,crit,change])
with (O/'Sources.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['ID','bloodmarkedRing','ascendancyBranch','upgradedCorruptedFire']);w.writerows(out)
