from pathlib import Path
import xml.etree.ElementTree as E,json,sys,hashlib
P=Path(sys.argv[1]);M=[]
for f in sorted(P.glob('B*.xml')):
 x=E.parse(f).getroot();b=x.find('Items/Item[@id="1"]')
 if 'Morior Invictus' not in b.text:continue
 b.text=b.text.replace('Rune: Emergent Vigour','Rune: Perfect Body Rune').replace('{enchant}{rune}Gain Maximum Energy Shield equal to 50% of total\nStrength Requirements of Equipped Armour Items','{enchant}{rune}+90 to maximum Life')
 i='G'+f'{len(M):03}';raw=E.tostring(x);(P/(i+'.xml')).write_bytes(raw);M.append(dict(id=i,source=f.stem,replace_illegal_shared_AncientAugment='Perfect Body Rune',sha256=hashlib.sha256(raw).hexdigest()))
(P.parent/'Method/wave6.json').write_text(json.dumps(M,indent=1));print(len(M))
