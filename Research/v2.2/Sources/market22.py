"""Aggregate public GGG currency receipts. These are not live equipment listings."""
import csv,json,sys,hashlib
from pathlib import Path
P=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/kitava-v22')
D=P/'root/Market';ref=json.loads((P/'prior/Market/GGG_Exchange_Reference.json').read_text())['items']
src=D/'currency_13UTC.json';o=json.loads(src.read_text());assert o['next_change_id']==1797775200
league='Conquerors of Wraeclast';rows=[x for x in o['markets'] if x['league']==league]
by={frozenset(r['market_pair']):r for r in rows}
coins={ref[n]['item']:n for n in ('Divine Orb','Chaos Orb','Exalted Orb')};d=ref['Divine Orb']['item'];selected={}
def metrics(a,b):
 r=by.get(frozenset((a,b)))
 if not r:return None
 selected[r['market_id']]=r
 def rat(k):
  x=r[k]; return x[b]/x[a] if x[a] else None
 v=sorted(x for x in (rat('lowest_ratio'),rat('highest_ratio')) if x is not None)
 return rat('volume_traded'),(v[0] if v else None),(v[-1] if v else None),r['volume_traded'][a]
denom={c: 1 if c==d else metrics(c,d)[0] for c in coins}
want={k:v for k,v in ref.items() if k in ('Divine Orb','Chaos Orb','Exalted Orb') or any(n in k for n in ('Desert Rune','Body Rune','Ox Idol','Liquid Despair','Liquid Disgust','Vaal Orb','Chaos Orb','Jeweller','Support Gem','Aldur','Legacy','Fracturing','Artificer'))}
want.update({"Serle's Triumph":{'item':'Metadata/Items/SoulCores/RuneWarpingAdditionalSuffix'},"Bloodvial of Sevira":{"item":"Metadata/Items/Currency/ConquerorsReforgeVampireJewellery","goldEachIfBought":2500},"Kamasa's Orb of Sacrifice":{"item":"Metadata/Items/Currency/CurrencyIncursionMutateCorruptionEnchantJewellery","goldEachIfBought":250},"Masterwork Rune":{"item":"Metadata/Items/SoulCores/RuneUpgrade","goldEachIfBought":1500},"Astrid's Creativity":{'item':'Metadata/Items/SoulCores/RuneWarpingAdditionalCraftedMod'}})
with (D/'Exchange_13UTC.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['item','pay_currency','paid_per_item_at_volume_ratio','endpoint_low','endpoint_high','unit_volume','historical_divine_equivalent','gold_per_received_item_if_known','id'])
 for name,p in want.items():
  a=p['item']
  for c,cn in coins.items():
   if a!=c and (m:=metrics(a,c)):w.writerow([name,cn,*m,(m[0]*denom[c] if m[0] is not None else None),p.get('goldEachIfBought',''),a])
out=dict(source='https://web.poecdn.com/api/currency-exchange/poe2/1797771600',sourceSha256=hashlib.sha256(src.read_bytes()).hexdigest(),next_change_id=o['next_change_id'],all_market_pairs=len(o['markets']),league=league,league_market_pairs=len(rows),divine_equivalents=denom,markets=list(selected.values()))
(D/'GGG_13UTC_selected.json').write_text(json.dumps(out,ensure_ascii=False,indent=1)+'\n')
print(out['sourceSha256'],len(rows),denom)
