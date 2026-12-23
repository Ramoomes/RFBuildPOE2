"""Reproduce closed-hour prices from an official immutable payload. No network/account calls."""
import argparse,csv,gzip,hashlib,io,json,re,zipfile
from datetime import datetime,timezone
from decimal import Decimal
from pathlib import Path
D=Decimal
LEAGUE='Conquerors of Wraeclast'
COINS=('Chaos','Exalted','Divine')
SRC='https://web.poecdn.com/api/currency-exchange/poe2/'
EXTRA=('Orb of Transmutation','Orb of Augmentation','Regal Orb','Exalted Orb','Chaos Orb','Divine Orb',"Gemcutter's Prism",'Vaal Orb',"Artificer's Orb","Armourer's Scrap","Blacksmith's Whetstone","Lesser Jeweller's Orb","Greater Jeweller's Orb","Perfect Jeweller's Orb","Preserved Cranium","Potent Liquid Ferocity","Ancient Potent Liquid Ferocity","Refined Xoph's Catalyst","Refined Neural Catalyst","Xoph's Catalyst","Neural Catalyst")
BASKETS={
    'Weapon_5_Lesser':{'Lesser Desert Rune':5},
    'Weapon_5_Greater':{'Greater Desert Rune':5},
    'Weapon_5_Perfect':{'Perfect Desert Rune':5},
    'Weapon_6_Greater_if_not_already_included':{'Greater Desert Rune':6},
    'Weapon_6_Perfect_if_not_already_included':{'Perfect Desert Rune':6},
    'Life_4_Greater':{'Greater Body Rune':4},
    'Life_4_Perfect':{'Perfect Body Rune':4},
    'Radiance_5_supports_increment_from_2_slots':{"Lesser Jeweller's Orb":1,"Greater Jeweller's Orb":1,"Perfect Jeweller's Orb":1},
    'Radiance_5_supports_increment_if_Lesser_free':{"Greater Jeweller's Orb":1,"Perfect Jeweller's Orb":1},
    'Puhuarte_1':{'Soul Core of Puhuarte':1},
    'Tecrod_1':{"Tecrod's Gaze":1},
    'Armourer_Scrap_1':{"Armourer's Scrap":1},
    'Generic_rare_attempt_not_recipe':{'Orb of Transmutation':1,'Orb of Augmentation':1,'Regal Orb':1,'Exalted Orb':3},
    'Jewels_7_Desecration_attempts_only':{'Preserved Cranium':7},
    'Jewels_7_one_Ferocity_each_attempts_only':{'Potent Liquid Ferocity':7},
    'Jewels_7_refined_fire_140_units_quantity_sensitivity':{"Refined Xoph's Catalyst":140},
    'Jewels_7_one_Vaal_each_attempts_only':{'Vaal Orb':7},
    'Jewels_7_requested_operations_once_NOT_expected_craft':{'Preserved Cranium':7,'Potent Liquid Ferocity':7,"Refined Xoph's Catalyst":140,'Vaal Orb':7},
    'Aldur_1_raw_supply_only':{"Aldur's Legacy":1},
    'Katla_1':{"Katla's Gloom":1},
    'RavenTouched_1':{'Raven-Touched Shard':1},
}
def dec(n):return '' if n is None else format(n.quantize(D('.00000001')),'f')
def rows_csv(path, rows):
    assert rows
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n'); w.writeheader();w.writerows(rows)
def main(v30,current,prior,out):
    z=zipfile.ZipFile(v30)
    root='Research/v3.0/Economy/'
    ref={x['label']:x['raw_id'] for x in csv.DictReader(io.StringIO(z.read(root+'Exchange_Coverage_v30.csv').decode()))}
    namepairs=re.findall(r'\["([^"\n]+)"\]\s*=\s*"([^"\n]+)"',z.read(root+'CurrencyNames_PoB.lua').decode())
    for name in EXTRA:
        hits=[i for i,n in namepairs if n==name]
        if len(hits)==1:ref[name]=hits[0]
    fees={x['label']:int(x['exchange_gold_per_received_unit']) for x in csv.DictReader(io.StringIO(z.read(root+'Exchange_Settled_v30.csv').decode())) if x['exchange_gold_per_received_unit']}
    quotes=[]; baskets=[]; meta=[]
    for fil in (prior,current):
        raw=fil.read_bytes(); raw=gzip.decompress(raw) if raw.startswith(b'\x1f\x8b') else raw
        src=json.loads(raw)
        ts=src['next_change_id']-3600; assert ts%3600==0
        fm=lambda i:datetime.fromtimestamp(i,timezone.utc).isoformat()
        bound=str(ts); indexed={frozenset(r['market_pair']):r for r in src['markets'] if r['league']==LEAGUE}
        assert len(indexed)==sum(r['league']==LEAGUE for r in src['markets'])
        def unit(a,b):
            if a==b:return None
            i,j=ref.get(a),ref.get(b)
            m=indexed.get(frozenset([i,j]))
            if m is None:return None
            n,k=[m['volume_traded'].get(s,0) for s in [i,j]]
            if n<=0 or k<=0:return None
            return D(k)/n,n,k,m['market_id']
        fx={'Chaos':unit('Divine','Chaos')[0],'Exalted':unit('Divine','Exalted')[0],'Divine':D(1)}
        for a in sorted(set(ref)|set(n for lines in BASKETS.values() for n in lines)):
            for b in COINS:
                if a==b:continue
                n=unit(a,b)
                quotes.append(dict(name=a,coin=b,settled_unit_ratio=dec(n[0]) if n else '',settled_units=n[1] if n else '',settled_paid=n[2] if n else '',direct_pair=n[3] if n else '',same_hour_divine_equivalent=dec(n[0]/fx[b]) if n else '',archived_gold_per_unit=fees.get(a,''),status='AGGREGATE_ONLY' if n else 'NO_PAIR_NOT_ZERO' if a in ref else 'NO_MATCHED_ID',utc_hour=fm(ts),league=LEAGUE,source=SRC+bound))
        for name,lines in BASKETS.items():
            for b in COINS:
                partial=[(line,q,unit(line,b)) for line,q in lines.items()]
                missing=[line for line,q,ns in partial if not ns]
                known=sum((q*ns[0] for _,q,ns in partial if ns),D(0))
                baskets.append(dict(material_basket=name,qty=json.dumps(lines,ensure_ascii=False,sort_keys=True),coin=b,known_subtotal=dec(known) if any(ns for _,q,ns in partial) else '',complete_materials_subtotal=dec(known) if not missing else '',complete_materials_div_equivalent=dec(known/fx[b]) if not missing else '',missing_pairs=' | '.join(missing),archived_exchange_gold_if_all_known=sum(q*fees[line] for line,q,_ in partial) if all(line in fees for line in lines) else '',gold_buyout='UNKNOWN',exact_finished_gear='UNKNOWN',all_build_price='HOLD',utc_hour=fm(ts),league=LEAGUE))
        meta.append(dict(source=SRC+bound,doc='https://www.pathofexile.com/developer/docs/reference#currencyexchange',utc_start=fm(ts),utc_end=fm(ts+3600),next_change_id=src['next_change_id'],rows_all=len(src['markets']),rows_league=len(indexed),raw_sha256=hashlib.sha256(raw).hexdigest(),currency_per_divine={k:dec(v) for k,v in fx.items()}))
    rows_csv(out/'Closed_Exchange_15UTC.csv',quotes)
    rows_csv(out/'Material_Baskets.csv',baskets)
    (out/'Exchange_Provenance.json').write_text(json.dumps(dict(league=LEAGUE,hours=meta,not_observed=['active orderbook','ready gear asks','instant buyout Gold','journey or craft expected cost'],trade2='NOT_QUERIED'),indent=2)+'\n')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('v30',type=Path);p.add_argument('current',type=Path);p.add_argument('prior',type=Path);p.add_argument('out',type=Path);a=p.parse_args();main(a.v30,a.current,a.prior,a.out)
