"""One real Bloodmark, replaces an explicit belt suffix. Matrix reports modeled rolls, not listings."""
import argparse,re,xml.etree.ElementTree as E,itertools,csv,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('root',nargs='?',default='/tmp/kitava-v22');a=p.parse_args();P=Path(a.root)
o=P/'root/Engine/Blood';o.mkdir(exist_ok=True,parents=True)
sources={'E0027':P/'prior/Presets/v2.1/H019_E0027.xml','FF2':P/'root/Engine/Replay/G-FF2-NoLegacy_exact_v22.xml'}
def item(r,k):
 n=r.find(f'Items/ItemSet/Slot[@name="{k}"]')
 return r.find(f'Items/Item[@id="{n.get("itemId")}"]') if n is not None else None
def save(r,d): d.write_bytes(E.tostring(r,encoding='utf-8',xml_declaration=True))
ledger=[]
for name,src in sources.items():
 r0=E.parse(src).getroot(); b0=item(r0,'Belt')
 if b0 is None or 'Rarity: RARE' not in b0.text:continue
 res=[('fire',r'\+[\d.]+% to Fire Resistance'),('chaos',r'\+[\d.]+% to Chaos Resistance'),('str',r'\+[\d.]+ to Strength')]
 for ring,swap,roll in itertools.product(('left','right'),res,(15,20)):
  r=E.parse(src).getroot();bt=item(r,'Belt'); drop=swap[0]; pat=swap[1]
  out=[];n=0
  for j,l in enumerate(bt.text.splitlines()):
   if re.search(pat,l) and n==0:
    out.append(f'{{tags:conquerors_vampire_mod}}{roll}% increased bonuses gained from {ring} Equipped Ring')
    n+=1
   else:out.append(l)
  if n==0:continue
  bt.text='\n'.join(out)+'\n'
  xml=o/f'{name}_Sevira_{ring}_{drop}_{roll}.xml'; save(r,xml)
  ledger.append([xml.stem,str(src.relative_to(P)),ring,drop,roll,'modeled recreation: apply Bloodmark before optional corruption; preserve base suffix count; no listed item'])
with (o/'Sources.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['ID','original','ring','removed_belt_suffix','bloodmarked_roll','source_status']);w.writerows(ledger)
