"""Reproduce closed hourly Conquerors settlements, never orders, using the two public GGG archives or supplied local compressed snapshots. No login, trades or character requests."""
import csv,datetime as dt,gzip,hashlib,json,sys,urllib.request
from pathlib import Path
from decimal import Decimal as D
OUT=Path(__file__).resolve().parent
IDs=json.loads((OUT/'ids.json').read_text())
LEAGUE="Conquerors of Wraeclast"
T0=1798002000
COINS=("Chaos","Exalted","Divine")
BASKETS={'5 Greater Desert':{'Greater Desert Rune':5},'6 Greater Desert':{'Greater Desert Rune':6},'5 Perfect Desert':{'Perfect Desert Rune':5},'6 Perfect Desert':{'Perfect Desert Rune':6},'4 Greater Body':{'Greater Body Rune':4},'4 Perfect Body':{'Perfect Body Rune':4},'Support sockets 2 to 5':{"Lesser Jeweller's Orb":1,"Greater Jeweller's Orb":1,"Perfect Jeweller's Orb":1},'Jewel seven - one attempt each NOT expected cost':{'Preserved Cranium':7,'Potent Liquid Ferocity':7,"Refined Xoph's Catalyst":140,"Vaal Orb":7},'Sanguar Oil (not legal ilvl56)':{'Sanguar Oil':1},'Vermilion Gold one attempt':{'Vermilion Gold':1},'Auric Gold one attempt':{'Auric Gold':1},'Eternal Gold one attempt':{'Eternal Gold':1},"Aldur unit no extraction guarantee":{"Aldur's Legacy":1}}
BASKETS['5 Lesser Desert']={'Lesser Desert Rune':5}
BASKETS['6 Lesser Desert']={'Lesser Desert Rune':6}
BASKETS['4 Lesser Body']={'Lesser Body Rune':4}
def fmt(x):return str(x.quantize(D('0.00000001'))) if x is not None else 'UNKNOWN'
def save(name,rows):
 with (OUT/name).open('w',encoding='utf8',newline='') as f:
  w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
rows=[];markets=[];provenance=[]
for stamp in (T0,):
 url='https://web.poecdn.com/api/currency-exchange/poe2/'+str(stamp)
 path=OUT/(str(stamp)+'.json.gz')
 if path.exists():raw=gzip.decompress(path.read_bytes())
 elif '--fetch' in sys.argv:raw=urllib.request.urlopen(url,timeout=30).read();path.write_bytes(gzip.compress(raw,mtime=0))
 else:raise RuntimeError('Missing historical snapshot; use --fetch to get the pinned closed hour')
 doc=json.loads(raw);assert doc['next_change_id']==stamp+3600
 league=[m for m in doc['markets'] if m['league']==LEAGUE]; pairs={frozenset(m['market_pair']):m for m in league};assert len(league)==len(pairs)
 def rate(name,coin):
  a,b=IDs[name],IDs[coin]
  if a==b:return D(1),None,None
  m=pairs.get(frozenset([a,b]))
  if not m:return None,None,None
  units,paid=m['volume_traded'][a],m['volume_traded'][b]
  if not(units and paid):return None,None,None
  return D(paid)/units,units,paid
 fac={c:rate('Divine',c)[0] for c in COINS}
 t=dt.datetime.fromtimestamp(stamp,tz=dt.timezone.utc).isoformat()
 provenance.append(dict(utc_start=t,url=url,next_change_id=doc['next_change_id'],raw_sha256=hashlib.sha256(raw).hexdigest(),league=LEAGUE,all_markets=len(doc['markets']),league_markets=len(league),coin_per_div={c:fmt(fac[c]) for c in COINS}))
 for name in sorted(IDs):
  for c in COINS:
   if IDs[name]==IDs[c]:continue
   ratio,units,paid=rate(name,c)
   markets.append(dict(utc_start=t,item=name,currency=c,settled_units=units,settled_paid=paid,settled_cost_per_unit=fmt(ratio),div_equiv=fmt(ratio/fac[c]) if ratio is not None and fac[c] is not None else 'UNKNOWN'))
 for basket,items in BASKETS.items():
  for c in COINS:
   rates=[(name,qty,rate(name,c)[0]) for name,qty in items.items()]
   missing=[name for name,qty,r in rates if r is None];subtotal=sum((qty*r for name,qty,r in rates if r is not None),D(0)); total=None if missing else subtotal
   rows.append(dict(utc_start=t,basket=basket,units=json.dumps(items,sort_keys=True),coin=c,known_subtotal=fmt(subtotal),closed_materials_total=fmt(total),div_equiv=fmt(total/fac[c]) if total is not None and fac[c] is not None else 'UNKNOWN',missing='|'.join(missing),finished_gear='UNKNOWN',gold_buyout='UNKNOWN'))
save('settled_markets.csv',markets);save('material_baskets.csv',rows);(OUT/'sources.json').write_text(json.dumps(provenance,indent=2)+'\n')
print(json.dumps(provenance,indent=1))
for x in rows:
 if x['utc_start'].startswith('2026-12-23T05') and (x['coin']=='Divine' or x['coin']=='Chaos'):
  print(x['basket'],x['coin'],x['closed_materials_total'],x['div_equiv'])

