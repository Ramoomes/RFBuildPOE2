#!/usr/bin/env python3
"""Extract reproducible official completed-hour CoW market records.
Rates are settlement volume ratios, not bids, seller availability, or exact gear prices.
"""
import argparse
from datetime import datetime, timezone
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

p=argparse.ArgumentParser()
p.add_argument('--names',type=Path,required=True)
p.add_argument('--out',type=Path,required=True)
p.add_argument('shots',nargs='+',type=Path)
a=p.parse_args()
names=dict(re.findall(r'\["([^"\n]+)"\] = "([^"\n]+)"',a.names.read_text()))
extra={
"Metadata/Items/SoulCores/RuneWarpingCreateJewelSocket":"Cadigan's Epiphany",
}
names.update(extra)
wanted=[
    "Divine Orb","Exalted Orb","Orb of Augmentation","Orb of Transmutation",
    "Regal Orb","Orb of Alchemy","Orb of Annulment","Greater Exalted Orb",
    "Greater Orb of Augmentation","Greater Orb of Transmutation","Vaal Orb",
    "Raw Bloodstone","Preserved Cranium","Ancient Collarbone","Preserved Collarbone",
    "Gnawed Collarbone","Fracturing Orb","Yugul's Orb of Sacrifice",
    "Neural Catalyst","Flesh Catalyst","Xoph's Catalyst","Refined Sibilant Catalyst",
    "Refined Neural Catalyst","Refined Flesh Catalyst","Refined Xoph's Catalyst",
    "Refined Carapace Catalyst","Refined Chayula's Catalyst","Refined Skittering Catalyst",
    "Sanguar Oil","Vermilion Gold","Auric Gold","Eternal Gold","Bloodvial of Sevira",
    "Potent Liquid Contempt","Ancient Potent Liquid Contempt",
    "Ancient Potent Liquid Melancholy","Ancient Potent Liquid Ferocity",
    "Ancient Concentrated Liquid Suffering","Ancient Concentrated Liquid Isolation",
    "Ancient Liquid Despair","Ancient Liquid Disgust","Essence of the Breach",
    "Vaal Catalysing Infuser","Sovereign Alloy",
    "Kamasa's Orb of Sacrifice","Vaal Cultivation Orb","Architect's Orb",
    "Greater Desert Rune","Perfect Desert Rune","Cadigan's Epiphany",
    "Atziri's Soul Core of Vitality",
]
payer={
    'CurrencyRerollRare':'Chaos',
    'CurrencyModValues':'Divine',
    'CurrencyAddModToRare':'Exalted',
}
rows=[]
evidence={"league":"Conquerors of Wraeclast","snapshots":[]}
for f in a.shots:
    data=f.read_bytes()
    x=json.loads(data)
    hour=int(f.stem.split('_')[-1])
    assert x['next_change_id']==hour+3600 and hour % 3600==0, f
    url=f"https://web.poecdn.com/api/currency-exchange/poe2/{hour}"
    utc=datetime.fromtimestamp(hour,timezone.utc).isoformat().replace('+00:00','Z')
    raw=[]
    cow=[r for r in x['markets'] if r['league']==evidence['league']]
    for r in cow:
        for item,pay in (r['market_pair'],r['market_pair'][::-1]):
            pay_name=payer.get(pay.split('/')[-1])
            name=names.get(item)
            if name not in wanted or pay_name is None or pay==item:
                continue
            vols=r['volume_traded']
            count,spend=vols.get(item,0),vols.get(pay,0)
            if count<=0 or spend<=0:
                continue
            rows.append(dict(hour_utc=utc,item=name,payer=pay_name,unit_volume=count,payer_volume=spend,
              settled_ratio=f'{Decimal(spend)/Decimal(count):.8f}',hour_source=url,market_id=r['market_id']))
            if r not in raw:raw.append(r)
    evidence['snapshots'].append(dict(closed_hour=utc,source=url,sha256=hashlib.sha256(data).hexdigest(),next_change_id=x['next_change_id'],all_pairs=len(x['markets']),cow_pairs=len(cow),matched_raw_pairs=raw))
a.out.mkdir(parents=True,exist_ok=True)
with (a.out/'Exchange_Closed_Hours.csv').open('w',newline='') as o:
    w=csv.DictWriter(o,list(rows[0]),lineterminator='\n')
    w.writeheader()
    w.writerows(sorted(rows,key=lambda r:(r['hour_utc'],r['item'],r['payer'])))
(a.out/'Official_Selected_Market_Evidence.json').write_text(json.dumps(evidence,separators=(',',':'))+'\n')
