import unittest
from verifica import forecast,read
from scelta import *
from unittest.mock import patch

class TestRanking(unittest.TestCase):
    def test_no_chain(self):
        g,step=groups([1.,.92,.84,.74,.62,.47])
        self.assertAlmostEqual(step,.1)
        self.assertEqual(list(g[:3]),[0,0,1])
        self.assertEqual(len(set(groups([1.,1.,1.])[0])),3)
    def test_market_scale(self):
        s=np.array([.9,.88,.86,.81,.76,.72,.68])
        np.testing.assert_array_equal(groups(s)[0],groups(10*s+1)[0])
    def test_budget(self):
        np.testing.assert_allclose(budget(np.array([1.,0.,-.1,.95]),.4,np.array([1,1,1,0],bool)),[.001,-1.,-1.,-1.])
    def test_stable_and_limits(self):
        f=pd.DataFrame({'vol21':[1.,1.,.1,.2],'trend21':[1.,1.,.1,.2]})
        o=reorder([1.,.99,.65,.6],f)
        self.assertEqual(o.rank_Insieme.tolist(),[1,2,3,4])
        self.assertEqual(o.rank_Sempre.tolist(),[3,4,1,2])
    def test_chronology(self):
        z=pd.read_pickle('tmp/quality.pkl')
        assert (z.latest<z.date).all()
        for m,g in z.groupby('market'):
            with np.load(P/'corrette'/f'{m}.npz') as raw:
                days=pd.DatetimeIndex(raw['dates'])
                cl=raw['close'];names=pd.Index(raw['names'])
            for row in g.itertuples():
                k=days.searchsorted(row.date)
                vals=cl[:,names.get_loc(row.ticker)].copy()
                vals[k:]=1e8
                i=indicators(vals[days<row.date])
                assert all(getattr(row,a)==v for a,v in i.items())
    def test_forward(self):
        x=read('base_duelli',True)
        assert x.latest.lt(x.date.dt.to_period('Q').dt.start_time).all()
        g=pd.read_pickle('tmp/train.pkl')
        with patch('verifica.save'):
            base=forecast(g)
            for cut in pd.to_datetime(['2022-01-01','2024-07-01','2026-10-01']):
                z=g.copy()
                z.loc[z.end>=cut,'error']=.123
                alt=forecast(z)
                mask=base.date.lt(cut+pd.DateOffset(months=3))
                pd.testing.assert_frame_equal(base[mask],alt[mask],check_exact=True)
    def test_controls(self):
        d=read('base_decisioni_comuni',True)
        assert d[d.action>0].groupby('market').size().sum()>0
        assert d[d.action>0].to_rank.between(1,10).all()
        assert d[d.action.gt(0)&d.arm.ne('Sempre')].gap.abs().le(1+EPS).all()
        b=read('B_proposte')
        assert (b.position==b.old_position+1).all() and (abs(b.gap)<=1+EPS).all()
