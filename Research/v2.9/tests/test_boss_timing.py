import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../models'))
from boss_timing import *

class Boss(unittest.TestCase):
    def test_only_strongest(self):
        r=evaluate(400,5,[(0,4,100),(1,2,120)],[])
        self.assertEqual(r['ignite_damage_horizon'],440)
        self.assertAlmostEqual(r['ttk_s'],3.6)
    def test_no_early_credit(self):
        r=evaluate(100,2,[(1,1,200)],[(.9,25)])
        self.assertEqual(r['ttk_s'],1.375);self.assertEqual(r['damage_horizon'],225)
    def test_exact_hits(self):
        r=evaluate(100,4,[],[(1,45),(2,55),(4,50)])
        self.assertEqual(r['ttk_s'],2);self.assertEqual(r['direct_damage_horizon'],150)
    def test_exhaustion_and_movement(self):
        o=Rotation(.5,1.,50.,100.)
        self.assertEqual(list(actions(o,10,100,0)),[0,1])
        self.assertEqual(list(actions(o,10,100,0,incoming_pause=.8)),[0,1.8])
        self.assertEqual(list(actions(o,4,49,100)),[])
        self.assertEqual(list(actions(o,8,50,20)),[0,2.5,5,7.5])
    def test_overlapping_impact_and_horizon(self):
        o=Rotation(.5,1.,0,100,3,.3)
        self.assertEqual([round(t,2) for t,d in impact_events(o,1,0,0)], [.5,.8])
        self.assertIs(evaluate(101,1,[],[(.5,100)])['ttk_s'],inf)
if __name__=='__main__':unittest.main()
