from datetime import datetime, timezone
from decimal import Decimal
import unittest
from budget29 import evaluate

TIME=datetime(2026,12,20,20,30,tzinfo=timezone.utc)
RATES={'Divine':Decimal(1),'Chaos':Decimal('24.27502406'),'Exalted':Decimal('320.85166558')}
NAME='ExactProfile'; SHA='a'*64
REF='https://www.pathofexile.com/trade2/search/poe2/Conquerors%20of%20Wraeclast/sample'
def row(name, price='12'):
    return dict(target_divine='1',candidate=NAME,digest=SHA,component_id=name,quantity='1',
       evidence_status='observed_exact_lot',total_price=price,price_currency='Chaos',total_Gold='250',
       quote_utc='2026-12-20T20:25:00Z',quote_ref=REF)
EXPECT={('1',NAME):{('hat',SHA),('gloves',SHA)}}
def result(rows,legal='PASS',expected=EXPECT):
    return evaluate(rows,TIME,RATES,{NAME:legal},expected)[0]
class ExactBudgetTests(unittest.TestCase):
    def test_quantified_full(self):
        x=result([row('hat'),row('gloves')])
        self.assertEqual(x['market_gate'],'WITHIN_CAP_AT_SAMPLE')
        self.assertEqual(x['complete_Gold'],'500')
        self.assertTrue(.988<float(x['complete_currency_total_D'])<.990)
    def test_over_cap(self):
        self.assertEqual(result([row('hat','13'),row('gloves','13')])['market_gate'],'OVER_CAP_AT_SAMPLE')
    def test_missing_not_free(self):
        a=row('hat','');a['evidence_status']='unverified'
        x=result([a,row('gloves')])
        self.assertEqual(x['market_gate'],'UNCONFIRMED')
        self.assertEqual(x['complete_currency_total_D'],'')
        self.assertEqual(x['complete_Gold'],'')
    def test_removed_row_detected(self):
        self.assertIn('manifest incomplete',result([row('hat')])['unverified_components'])
    def test_all_removed(self):
        self.assertIn('all components missing',result([])['unverified_components'])
    def test_status_order(self):
        self.assertEqual(result([row('hat'),row('gloves')],legal='HOLD')['market_gate'],'UNCONFIRMED')
    def test_no_exact_key_no_verified(self):
        self.assertEqual(result([row('hat'),row('gloves')],expected=None)['market_gate'],'UNCONFIRMED')
    def test_decline_aggregate_even_with_a_number(self):
        a=row('hat');a['evidence_status']='ninja_aggregate'
        self.assertEqual(result([a,row('gloves')])['market_gate'],'UNCONFIRMED')
    def test_wrong_league(self):
        a=row('hat');a['quote_ref']=REF.replace('Conquerors%20of%20Wraeclast','Standard')
        self.assertEqual(result([a,row('gloves')])['market_gate'],'UNCONFIRMED')
    def test_stale(self):
        a=row('hat');a['quote_utc']='2026-12-20T19:25:00Z'
        self.assertEqual(result([a,row('gloves')])['market_gate'],'UNCONFIRMED')
    def test_no_missing_gold(self):
        a=row('hat');a['total_Gold']=''
        self.assertEqual(result([a,row('gloves')])['market_gate'],'UNCONFIRMED')
    def test_duplicate_rejected(self):
        self.assertIn('duplicate',result([row('hat'),row('hat'),row('gloves')])['unverified_components'])
    def test_profile_digest_pinned(self):
        a=row('hat');a['digest']='b'*64
        self.assertIn('manifest incomplete',result([a,row('gloves')])['unverified_components'])

if __name__=='__main__': unittest.main()
