import unittest
import numpy as np
from unica import integrate,decision,indicators,target

class UnicaTest(unittest.TestCase):
    def setUp(self):
        day=np.arange(64)
        self.smooth=np.exp(.001*day)
        self.rough=np.exp(.001*day+.04*(day%2))

    def test_concordance(self):
        z=decision(.75,self.rough,self.smooth)
        self.assertEqual(z['agreement'],-1)
        self.assertAlmostEqual(z['Insieme'],.65)
        self.assertAlmostEqual(z['Neutro'],.70)
        self.assertAlmostEqual(z['Insieme5'],.70)

    def test_limit_no_reversal(self):
        self.assertEqual(target(2/3,1),.75)
        self.assertEqual(target(.25,-1),.25)
        self.assertEqual(target(.53,-1),.5)
        self.assertEqual(target(.45,1),.5)
        self.assertEqual(target(.5,1),.5)

    def test_missing_and_singles(self):
        for other in [np.ones(64),np.full(72,np.nan),self.smooth[:63],np.zeros(64),self.rough]:
            self.assertEqual(integrate(.75,.25,self.rough,other),(.75,.25))
        self.assertEqual(integrate(0.,.5,self.rough,self.smooth),(0.,.5))

    def test_cash_and_swap(self):
        x=integrate(.375,.125,self.rough,self.smooth)
        np.testing.assert_allclose(x,[.325,.175])
        np.testing.assert_allclose(x,integrate(.125,.375,self.smooth,self.rough)[::-1])

    def test_disagree(self):
        # A gentle downtrend is less volatile but has longer and deeper drawdowns.
        down=self.smooth[::-1]
        z=decision(.75,down,self.rough)
        self.assertEqual(z['vol_vote'],1)
        self.assertNotEqual(z['quality_vote'],1)
        self.assertEqual(z['Insieme'],.75)

    def test_scale_and_history(self):
        self.assertEqual(integrate(.75,.25,self.rough,self.smooth),
                         integrate(.75,.25,np.r_[np.nan,-1,self.rough*2],self.smooth*4))
if __name__=='__main__':unittest.main()
