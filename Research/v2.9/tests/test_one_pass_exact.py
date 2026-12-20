import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(__file__),'../models'))
from one_pass_exact import Build,calc,integrate

def b(r=3.,s=1.,c=1.,d=4.):
    return Build('x',100.,d,r,s,c,12000,400,'unit')

class Tests(unittest.TestCase):
    def test_one_check_and_exit(self):
        x=calc(b(),0,50,1,.5)
        self.assertEqual(x[:5],(1,1,1,.5,.5))
        self.assertAlmostEqual(x[5][0],12.5)
        self.assertAlmostEqual(x[5][1],50)
    def test_phase_threshold_gate(self):
        self.assertEqual(calc(b(),0,50,.4,.25)[1],1)
        self.assertAlmostEqual(calc(b(s=2),0,50,.4,.25)[1],.25)
        self.assertEqual(calc(b(),0,50,.5,.24)[1],0)
    def test_expiry_at_boundary(self):
        self.assertEqual(calc(b(s=.01),0,50,4,.2)[1],0)
        self.assertEqual(calc(b(s=.01),0,50,3.99,.2)[1],1)
    def test_geometry(self):
        self.assertEqual(calc(b(),3,50,1,1)[1],0)
        self.assertAlmostEqual(calc(b(),1.8,50,1,1)[0],.8)
    def test_insufficient_total(self):
        self.assertEqual(calc(b(),0,401,1,.5)[2],0)
        self.assertEqual(calc(b(),0,400,1,.5)[2],1)
    def test_integration(self):
        self.assertAlmostEqual(integrate(5,1,3,1),2)
        self.assertAlmostEqual(integrate(3,1,3,1),1.5)
        self.assertAlmostEqual(integrate(2,1,3,1),.5)
        self.assertEqual(integrate(1,1,3,1),0)
    def test_negative(self):
        with self.assertRaises(ValueError): calc(b(),0,50,0,.5)
    def test_refine_grid(self):
        for k in range(10):
            t=.4*k; a,b,d=.35,1.76,.9
            points=[a+(i+.5)*(b-a)/20000 for i in range(20000)]
            brute=sum(min(d,max(0,t-s)) for s in points)*(b-a)/len(points)
            self.assertAlmostEqual(integrate(t,a,b,d),brute,places=7)
if __name__=='__main__': unittest.main()
