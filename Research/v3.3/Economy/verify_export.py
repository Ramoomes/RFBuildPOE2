"""Offline verification of release evidence and selected code artifacts."""
import base64,csv,gzip,hashlib,json,sys,xml.etree.ElementTree as E,zlib
from pathlib import Path
P=Path(sys.argv[1]); cases=Path(sys.argv[2]); prep=P/'Selected_MidPoB'
def rd(n):return list(csv.DictReader((P/n).open()))
pot=rd('Mid_Grid_Results.csv'); mp={q['id']:q for q in pot}
assert len(mp)==len(pot); cert=json.loads((P/'Mid_Grid_Summary.json').read_text())
assert len(mp)==cert['unique_observed']
assert sum(q['parity']=='STABLE_DEV_EXACT' for q in pot)==cert['matched_dual_pin']
assert all(q['whole_price']=='HOLD' and q['live']=='UNMEASURED' for q in pot)
assert all(q['total_cost']=='HOLD' and q['game']=='UNMEASURED' for q in rd('Milestone_Ladder.csv'))
r=[q for q in rd('Closed_Exchange_15UTC.csv') if q['utc_hour']=='2026-12-21T15:00:00+00:00']
assert len(r)>120 and any(q['status']=='NO_PAIR_NOT_ZERO' and not q['settled_unit_ratio'] for q in r)
raw=gzip.decompress((P/'exchange_1797865200.json.gz').read_bytes())
ref=json.loads((P/'Exchange_Provenance.json').read_text())['hours'][-1]
assert hashlib.sha256(raw).hexdigest()==ref['raw_sha256'];assert json.loads(raw)['next_change_id']==ref['next_change_id'];assert sum(x['league']=='Conquerors of Wraeclast' for x in json.loads(raw)['markets'])==3680
b=rd('Material_Baskets.csv')
assert all((bool(q['missing_pairs'])!=bool(q['complete_materials_subtotal'])) and q['all_build_price']=='HOLD' for q in b)
assert all(q['physical_build_legal']=='NOT_PROVEN_BY_RUNTIME' for q in rd('Mid_Grid_Pairs.csv'))
prep.mkdir(exist_ok=True)
selected=['D29__5G__F4__2VNoPaleMegal','D29__5G__F6W__2VNoPaleMegal','D29__6GW__F6W__2VNoPaleMegal']
for k in selected:
 assert k in mp;kx=mp[k]
 assert kx['parity']=='STABLE_DEV_EXACT' and not kx['runegate'] and kx['req_pass']=='True'
 by=(cases/'Grid'/f'{k}.xml').read_bytes()
 assert hashlib.sha256(by).hexdigest()==kx['sha256']
 xml=E.fromstring(by);assert 'HOLD' not in xml.find('Build').get('ascendClassName','')
 code=base64.urlsafe_b64encode(zlib.compress(by,9)).rstrip(b'=')
 assert zlib.decompress(base64.urlsafe_b64decode(code+b'='*(-len(code)%4)))==by
 (prep/f'{k}.xml').write_bytes(by)
 (prep/f'{k}.pob.txt').write_bytes(code+b'\n')
print('PASS exact raw hash, league bounds, no missing-pair-as-zero, no lab-to-market promotion, '+str(len(selected))+' exact XML/import-code round trips.')
