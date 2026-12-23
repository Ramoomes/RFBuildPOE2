"""Independent conditional modern low-fire Candlemaker exemplar; not the owner's roll. All other items unchanged."""
from pathlib import Path
from xml.etree import ElementTree as X
import sys
base,out=map(Path,sys.argv[1:3]);out.mkdir(exist_ok=True)
for f in sorted(base.glob('PoB_Practical/*/Kitava-Adaptive-L0??.xml')):
 r=X.parse(f);level=int(r.find('Build').get('level'))
 if not 45<=level<=90:continue
 sid=r.find('Items/ItemSet/Slot[@name="Gloves"]').get('itemId')
 r.find('Items/Item[@id="'+sid+'"]').text="""
Rarity: UNIQUE
Candlemaker
Sombre Gloves
Item Level: 45
Implicits: 1
Grants Skill: Level 1 Candlemaker's Incinerate
50% increased Energy Shield
30% increased Fire Damage
20% reduced Cold Damage
+40% to Fire Resistance
-10% to Cold Resistance
Flammability Magnitude is doubled
"""
 r.write(out/(f.stem+'-Candle.xml'),encoding='utf-8')
