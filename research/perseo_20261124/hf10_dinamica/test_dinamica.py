import unittest
from previsioni10 import *
from valutazione import read_csv

class StabilityTests(unittest.TestCase):
    def test_constant(self):
        for rate in [-.02,0,.02]:
            v=dyn.measure(np.exp(np.arange(101)*rate))
            for h in HORIZONS:
                self.assertAlmostEqual(v['G'+str(h)],float(rate>0))
                self.assertAlmostEqual(v['D'+str(h)],0.)
                self.assertAlmostEqual(v['A'+str(h)],0.)
    def test_turn(self):
        x=np.exp(np.r_[np.zeros(81),np.arange(1,21)*.01])
        d=dyn.measure(x)
        self.assertAlmostEqual(d['G20'],1.)
        self.assertAlmostEqual(d['D20'],1.)
        self.assertAlmostEqual(d['A20'],1.)
        v=dyn.measure(np.roll(x, -20))
        self.assertEqual(v['G20'],0.)
        self.assertAlmostEqual(v['D20'],-1.)
        self.assertAlmostEqual(v['A20'],-2.)
    def test_cutoff(self):
        x=np.exp(.02*np.arange(101))
        self.assertIsNone(dyn.measure(x[:-1]))
        self.assertEqual(dyn.measure(np.r_[1.,x]),dyn.measure(x))
        self.assertEqual(dyn.measure(np.r_[x,0.,np.nan])['gaps101'],2)
    def test_panel(self):
        z=read('indicatori',True)
        self.assertTrue(pd.to_datetime(z.latest).lt(z.date).all())
        self.assertTrue(z.groupby(K).position.size().eq(10).all())
        self.assertTrue(z[RANGE[:3]].ge(0).all().all() and z[RANGE[:3]].le(1).all().all())
        for a in ORDER10:self.assertTrue(z.groupby(K)['rank_'+a].nunique().eq(10).all())
    def test_forecast(self):
        v8.ORDER=ORDER10
        x,o,y=v8.outcomes('base')
        p=pairs(pd.read_pickle('tmp/quality.pkl'),x)
        cols=pr.PAIR+[k+c for k in ['diff_','near_diff_'] for c in ['R20','R40','R60','R80','R100']+RANGE]
        ref=read('base_coppie',True)
        for cut in pd.to_datetime(['2022-01-01','2024-07-01','2026-10-01']):
            v=p.copy()
            v.loc[v.end.ge(cut),['error','delta']]=[1.,2.]
            pred,_=pr.predict(v,cols,[],pr.TP,'pos')
            m=ref.merge(pred[J+['Base_error','Base_delta']],on=J,validate='1:1')
            g=m[m.date.lt(cut+pd.DateOffset(months=3))]
            for t in pr.TP:np.testing.assert_allclose(g['Base_'+t],g['DA_'+t],atol=1.e-12,rtol=0.)
    def test_filters(self):
        s=read('azioni',True)
        a=s[s.Filtro.gt(0)]
        self.assertTrue(((a.old_D60<-EPS)&(a.new_D60>EPS)&a.same).all())
        self.assertTrue((a.Filtro==a.Settimane).all())
        for arm in MAIN:self.assertTrue(s.loc[s[arm].gt(0),'same'].all())
    def test_bands(self):
        for name,n in [('pred_bande',36),('avviso_bande',24),('conto_bande',87),('utilita_bande',60)]:
            v=read_csv(name).query("block==6 and start=='2022-01' and version=='base'")
            self.assertEqual(len(v),n)
            self.assertGreaterEqual(v.n.min(),24)
            self.assertTrue(v.loc[v.s.notna(),'lo'].le(v.loc[v.s.notna(),'hi']).all())
    def test_selection(self):
        g=read_csv('criteri')
        self.assertEqual(len(g),27)
        self.assertTrue((g.ok_all<=g.candidate_rule).all())
        self.assertTrue(g.groupby('arm').ok_all.nunique().eq(1).all())
if __name__=='__main__':unittest.main()
