"""Run offline: python verify_economy.py <Public directory> [compressed raw official hour]."""
from pathlib import Path
from decimal import Decimal as D
from datetime import datetime,timezone,timedelta
import csv,json,hashlib,gzip,sys
from quote_gate import calc
def verify(p,raw=None):
 rows=lambda f:list(csv.DictReader((p/f).open(encoding='utf8')))
 src=json.loads((p/'Market_Source.json').read_text());t=rows('Exchange.csv');b=rows('Input_Baskets.csv');s=rows('Rune_Marginals.csv');q=rows('Exact_Quote_Blank.csv');r=rows('Public_Item_Registry.csv')
 assert len(t)==115 and len(b)==27 and len(s)==54 and len(q)==len(r)==86
 assert len({(x['profile'],x['slot']) for x in r})==len(r)
 assert sum(x['exact_separate_donor']=='ARCHIVED_EXACT' for x in r)==1
 assert all(abs(D(x['paid_per_item'])-D(x['units_paid'])/D(x['units_received']))<D('1e-8') for x in t)
 assert all(x['item_price']=='UNKNOWN' for x in b)
 assert not any(x['material_subtotal'] for x in b if x['status']=='MISSING_PAIR')
 v=lambda n: D(next(x['material_subtotal'] for x in b if x['label']==n and x['coin']=='Chaos'))
 assert v('6 Greater Desert + 4 Greater Body').quantize(D('.0001'))==D('3.2967') and v('6 Perfect Desert + 4 Perfect Body').quantize(D('.0001'))==D('302.1579')
 ds=[x for x in s if x['slots_filled']=='6' and x['amulet_fire']=='6'];assert len(ds)==7
 assert len({(x['dry'],x['resists'],x['radius'],x['regen'],x['ehp']) for x in ds})==1
 assert D(ds[0]['model_active_delta_vs_all_greater']).quantize(D('.1'))==D('45629.5')
 assert len(rows('Base_Gates.csv'))>=45 and len(rows('Affix_Gates.csv'))>=450
 n=datetime.now(timezone.utc);k=q[0]['profile'];x=calc(q,q,k,n);assert x['status']=='HOLD_DATA' and x['missing_slots'] and x['priced_gear_divine']=='0'
 fixtures=[dict(s) for s in q if s['profile']==k];a=fixtures[0];a.update(disposition='offer',quote_ref='SYNTHETIC-TEST',observed_utc=n.isoformat(),league='Conquerors of Wraeclast',unit_currency='Divine',total_amount='3',instant_buyout_gold='1000',candidate_signature=a['required_signature'])
 assert calc(q,fixtures,k,n,D('2'),None)['status']=='OVER_MINIMUM'
 assert calc(q,fixtures,k,n+timedelta(hours=3),D('5'),D('0'))['invalid']
 a['candidate_signature']='wrong';assert calc(q,fixtures,k,n)['invalid'];a['candidate_signature']=a['required_signature']
 for f in fixtures[1:]:f.update(disposition='owned',verified_owned_or_self_found='yes',candidate_signature=f['required_signature'])
 assert calc(q,fixtures,k,n,D(5),D(0))['status']=='EQUIPMENT_INPUTS_ONLY'
 assert calc(q,fixtures+fixtures[:1],k,n)['invalid'] and calc(q,fixtures,k,n)['whole_plan_affordability']=='NOT_CERTIFIED'
 if raw:
  data=raw.read_bytes(); data=gzip.decompress(data) if raw.suffix=='.gz' else data
  assert hashlib.sha256(data).hexdigest()==src['response_sha256'] and json.loads(data)['next_change_id']==1797865200
 return 'PASS: 115 currency rows; 27 material cells; 54 A/B rows; 86 slot inputs; affix/base coverage; missing, stale, duplicate, unverified ownership, signature, budget and whole-kit guards; official response digest verified' if raw else 'PASS: derived tables and quote controls (raw not supplied)'
if __name__=='__main__':print(verify(*map(Path,sys.argv[1:])))

