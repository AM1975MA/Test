import unittest
from confronti09 import *

class TestGrowth(unittest.TestCase):
    def test_equal_totals(self):
        r=np.log(1.09)/3
        self.assertAlmostEqual(growth.growth([r,r,r]),1.)
        self.assertAlmostEqual(growth.growth([3*r,0,0]),1/9)
        self.assertEqual(growth.growth([-r,-r,-r]),0.)
        self.assertEqual(growth.growth([0.,0.,0.]),0.)
        self.assertLess(growth.growth([2*r,-r,2*r]),1.)
    def test_history(self):
        x=10*np.exp(.02*np.arange(64))
        self.assertIsNone(growth.measure(x[:-1]))
        self.assertAlmostEqual(growth.measure(x)['G'],1.)
        a=growth.measure(x)
        b=growth.measure(np.r_[9.,x,np.nan])
        for k in ['G','G21','G63','G60','R21','R63']:self.assertAlmostEqual(a[k],b[k])
        self.assertEqual(b['missing'],1)
        self.assertEqual(growth.measure(x[::-1])['G'],0.)
    def test_ranking(self):
        vals=read('indicatori',True)
        self.assertTrue(vals.groupby(K).position.size().eq(10).all())
        for col in ['G','G21','G63','G60']:self.assertTrue(vals[col].between(0,1).all())
        self.assertTrue(pd.to_datetime(vals.latest).lt(vals.date).all())
        self.assertTrue(vals.groupby(K).rank_Integrata.sum().eq(55).all())
    def test_no_future_info(self):
        for name,ctrl,extra,targets,k in [('single',BASE,['G'],TF,'position'),('pair',PAIR,['dg','near_dg'],TP,'pos')]:
            sample=pd.read_pickle('tmp/'+name+'.pkl')
            full,_=predict(sample,ctrl,extra,targets,k)
            for cut in pd.to_datetime(['2022-01-01','2024-07-01','2026-10-01']):
                minus=sample.copy()
                minus.loc[minus.end>=cut,targets]=0.
                check,_=predict(minus,ctrl,extra,targets,k)
                mask=full.date.lt(cut+pd.DateOffset(months=3))
                pd.testing.assert_frame_equal(full[mask],check[mask],check_exact=True)
    def test_budget_and_confirmation(self):
        q=read('azioni',True)
        self.assertTrue(q.loc[q.Conferma.gt(0),'diff_G'].gt(0).all())
        self.assertTrue(q.loc[q.Conferma.gt(0),'Conferma'].eq(q.loc[q.Conferma.gt(0),'Avviso']).all())
        self.assertTrue(q.loc[q.Completa.gt(0),'missing64'].eq(False).all())
    def test_tied_trios(self):
        np.testing.assert_allclose(allocation([0.]*10),.1)
        np.testing.assert_allclose(allocation([1.]*4+[0.]*6),[.25]*4+[0.]*6)
    def test_prior_equivalence(self):
        prev=pd.read_csv(ROOT/'results/metriche.csv').query('arm=="Insieme"')
        new=pd.read_csv('results/metriche.csv').query('arm=="Insieme"')
        for f in ['cagr','orders','maxdd','fees']:
            np.testing.assert_allclose(prev.set_index(KEY+['period']).sort_index()[f],
                                       new.set_index(KEY+['period']).sort_index()[f],rtol=0.,atol=1.e-7)
