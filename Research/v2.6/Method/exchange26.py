#!/usr/bin/env python3
"""Official completed-hour traded-volume ratios, not current bids or item prices."""
from pathlib import Path
import csv,json,re,sys
raw,cur,out=map(Path,sys.argv[1:])
x=json.loads(raw.read_text());assert x["next_change_id"]==1797789600
names=dict(re.findall(r'\["([^"\n]+)"\] = "([^"\n]+)"',cur.read_text()))
payers={'CurrencyRerollRare':'Chaos','CurrencyModValues':'Divine','CurrencyAddModToRare':'Exalted'}
wanted={'Vermilion Forgemark','Auric Forgemark','Eternal Forgemark','Sanguar Oil','Sanguar Resin','Sanguar Thread','Raw Bloodstone',"Bloodvial of Sevira","Bloodvial of Komaki","Bloodvial of Eldra","Bloodvial of Rithva",'Fracturing Orb','Neural Catalyst','Refined Neural Catalyst','Flesh Catalyst','Essence of Breach','Essence of the Breach','Vaal Catalysing Infuser','Omen of Catalysing Exaltation',"Atziri's Soul Core of Vitality",'Greater Desert Rune','Perfect Desert Rune','Sovereign Alloy','Divine Orb'}
with out.open('w',newline='') as o:
 w=csv.writer(o);w.writerow(['league','hour_utc','item','payer','item_volume','payer_volume','payer_per_item','market_id'])
 for z in x['markets']:
  if z['league']!='Conquerors of Wraeclast':continue
  for a,b in (z['market_pair'],z['market_pair'][::-1]):
   n=names.get(a)
   p=payers.get(b.split('/')[-1])
   if n not in wanted or not p or a==b or (n=='Divine Orb' and p=='Divine'):continue
   m=z['volume_traded']; v,q=m.get(a,0),m.get(b,0)
   if v and q:w.writerow([z['league'],'2026-12-20T17:00:00Z',n,p,v,q,f'{q/v:.8f}',z['market_id']])
