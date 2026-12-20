import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../models'))
from pareto29 import compare,dominates
class Tests(unittest.TestCase):
    def test_loss_not_dominated(self):
        a={'damage':1,'def':2};b={'damage':2,'def':1}
        self.assertFalse(dominates(a,b,('damage','def')))
        self.assertFalse(dominates(b,a,('damage','def')))
    def test_equal_and_different(self):
        a={'damage':1,'def':2};b={'damage':1,'def':3}
        self.assertTrue(dominates(b,a,('damage','def')))
        self.assertFalse(dominates(a,a,('damage','def')))
    def test_zero_or_missing(self):
        self.assertEqual(compare(0,1),(1,''))
        self.assertEqual(compare('',1),('',''))
if __name__=='__main__':unittest.main()
