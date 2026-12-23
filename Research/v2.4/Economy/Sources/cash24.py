#!/usr/bin/env python3
"""Evaluate read-only public API samples; no service authorization or trade actions."""
import csv,json,hashlib,re,sys
from pathlib import Path
P=Path(__file__).resolve().parent
R=Path(sys.argv[1]); D=P/'raw'
api='https://poe.ninja/docs/api#stash-item-overview'
baseurl='https://poe.ninja/poe2/api/economy/stash/current/item/overview?league=Conquerors%20of%20Wraeclast&type='
names={"Ashcaller","The Searing Touch","Guiding Palm of the Heart","Runeseeker's Call","Radiant Grief","Candlemaker","Edyrn's Tusks","Cloak of Flame","Seven-League Step","Birth of Fury","Thunderstep","Windscream","Wanderlust","Chernobog's Pillar","Sunsplinter","Svalinn","Tabula Rasa","Blackbraid","Blackflame","Fireflower","Solerai's Radiance","Cracklecreep","Beacon of Azis","Igniferis","Voices","Against the Darkness","Megalomaniac","Heart of the Well","Pale Sovereign's Demand","Prism of Belief"}
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ninja=[]
rows=[]
for p in sorted(D.glob('ninja_*.json')):
 j=json.loads(p.read_text()); u=baseurl+p.stem.replace('ninja_','',1)
 for x in j['lines']:
  if x['name'] not in names:continue
  core=j['core'];x={k:v for k,v in x.items() if k not in ('sparkLine','flavourText','icon')}
  ninja.append(dict(url=u,raw_sha256=sha(p),core=core,selected=x))
  pr=x['primaryValue']; rawurl='https://poe.ninja/poe2/economy/conquerorsofwraeclast/'
  rows.append([x['name'],x['baseType'],x['detailsId'],x.get('levelRequired'),x.get('listingCount'),pr,round(pr*core['rates']['chaos'],5),round(pr*core['rates']['exalted'],5),core['primary'],u,'aggregate only; no exact roll/lot, no Gold; listings not realized sales'])
def write(name,header,rows):
 with (P/name).open('w',newline='') as f:
  c=csv.writer(f);c.writerow(header);c.writerows(rows)
write('Stash_Aggregates.csv',['name','base','item_group','aggregate_level_required','listing_count','primary_rate','derived_c','derived_ex','primary','source','scope'],rows)
(P/'Stash_Aggregates_Selected.json').write_text(json.dumps(ninja,ensure_ascii=False,indent=1)+'\n')
keys=json.loads((R/'Market/GGG_Exchange_Reference.json').read_text())['items']
keys={k:v for k,v in keys.items() if any(z in k for z in ('Divine','Chaos','Exalted','Desert Rune','Body Rune','Iron Rune','Ox Idol','Liquid','Artificer','Jeweller','Vaal Orb','Catalyst','Armourer'))}
keys.update({
 'Perfect Flux':{'item':'Metadata/Items/Currency/CurrencyUpgradeInherentTo20'},
 "Serle's Triumph":{'item':'Metadata/Items/SoulCores/RuneWarpingAdditionalSuffix'},
 'Bloodvial of Sevira':{'item':'Metadata/Items/Currency/ConquerorsReforgeVampireJewellery','goldEachIfBought':2500},
 "Kamasa's Orb of Sacrifice":{'item':'Metadata/Items/Currency/CurrencyIncursionMutateCorruptionEnchantJewellery','goldEachIfBought':250},
 'Masterwork Rune':{'item':'Metadata/Items/SoulCores/RuneUpgrade','goldEachIfBought':1500}})
nameslua=R.parent/'primary/engine/src/Data/CurrencyNames.lua'
if nameslua.exists():
 for id,name in re.findall(r'\["([^"]+)"\]\s*=\s*"([^"]+)"',nameslua.read_text()):
  if name not in keys and (name.endswith('Catalyst') or name in ('Omen of Light','Omen of Dextral Erasure','Omen of Sinistral Erasure','Greater Exalted Orb','Perfect Exalted Orb','Perfect Regal Orb','Perfect Chaos Orb')):keys[name]={'item':id}
p=D/'official_exchange_1797782400.json';j=json.loads(p.read_text())
assert j['next_change_id']==1797786000
by={frozenset(x['market_pair']):x for x in j['markets'] if x['league']=='Conquerors of Wraeclast'}
coins={v['item']:k for k,v in keys.items() if k in ['Divine Orb','Chaos Orb','Exalted Orb']}
div=keys['Divine Orb']['item']
def q(a,b):
 x=by.get(frozenset((a,b)))
 if not x:return None
 v=x['volume_traded']
 if not v.get(a) or not v.get(b):return None
 ends=sorted(z[b]/z[a] for n in ('lowest_ratio','highest_ratio') if (z:=x[n]).get(a) and z.get(b))
 return v[b]/v[a],ends[0],ends[-1],v[a],x
coin_d={c:1 if c==div else q(c,div)[0] for c in coins}
selected={}
rows=[]
for k,v in sorted(keys.items()):
 i=v['item']
 for c,n in coins.items():
  if i!=c and (result:=q(i,c)):
   price,l,h,count,raw=result
   selected[raw['market_id']]=raw
   rows.append([k,n,price,l,h,count,price*coin_d[c],v.get('goldEachIfBought',''),i])
write('GGG_Exchange_16z.csv',['item','pay','volume_ratio_pay_per_item','hourly_endpoint_low','hourly_endpoint_high','volume_units','historical_divine_equivalent','gold_each_receive_if_known','id'],rows)
(P/'GGG_Exchange_16z_Selected.json').write_text(json.dumps(dict(source='https://web.poecdn.com/api/currency-exchange/poe2/1797782400',source_sha256=sha(p),next_change_id=j['next_change_id'],league_market_pairs=len(by),rates_coin_per_divine={coins[c]:1/v for c,v in coin_d.items()},markets=list(selected.values())),indent=1)+'\n')
print({coins[c]:1/v for c,v in coin_d.items()})
for name in ['Perfect Flux',"Perfect Jeweller's Orb",'Greater Desert Rune','Perfect Desert Rune','Greater Body Rune','Perfect Body Rune','Ox Idol','Masterwork Rune',"Serle's Triumph","Kamasa's Orb of Sacrifice",'Bloodvial of Sevira','Liquid Despair','Liquid Disgust']:
 print(name,[(r[1],round(r[2],4),round(r[6],4),r[7]) for r in rows if r[0]==name])
print('unique rows',len(ninja),'exchange rows',len(rows))
