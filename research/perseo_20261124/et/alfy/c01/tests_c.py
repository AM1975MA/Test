from ingest import *
import pytest
from repair_eu import repair,measure
from repair_us import modify
from us_direct import calibrate
from repair_eu import lag,good
from ariva import extract
from src.data import C
def panel(n=320,w=4):
    rng=np.random.default_rng(42)
    c=np.cumprod(1+rng.normal(0,.01,(n,w)),axis=0)*100
    v=np.full_like(c,30000.)
    return [c*.999,c*1.04,c*.96,c,v,c.copy(),np.ones_like(v),np.zeros_like(v)]
def setup():
    a=panel()
    aux=[v.copy() for v in a[:5]]
    blank=[v*np.nan for v in aux]
    ref=np.ones_like(a[0],bool)
    return a,aux,blank,ref
def test_gate():
    require()
    assert C['adv_min']==1e6 and C['clone_corr']==.98
def test_repair_uses_past():
    a,b,e,r=setup()
    a[4][270:273]=0
    x,c,_=repair(a,b,e,e,r,r,r)
    assert (c[270:273]==1).all()
    assert np.count_nonzero(c)==12
    assert (x[4][270]==30000).all()
    for data in (a,b):
        for v in data:v[273:]=0
    y,d,_=repair(a,b,e,e,r,r,r)
    np.testing.assert_array_equal(c[:273],d[:273])
    for u,v in zip(x,y):np.testing.assert_array_equal(u[:273],v[:273])
def test_reject_future_anchor():
    a,b,e,r=setup()
    a[4][:5]=np.nan
    _,c,_=repair(a,b,e,e,r,r,~r)
    assert not c[:5].any()
def test_no_ariva_standalone():
    a,b,e,r=setup()
    a[4][270]=0
    _,c,_=repair(a,e,b,e,r,r,r)
    assert not c.any()
def test_no_unverified_monthly():
    a,b,e,r=setup()
    for k in a:k[:99]=np.nan
    _,c,_=repair(a,b,e,e,r,r,~r)
    assert not c[:99].any()
    x,c,_=repair(a,b,e,e,r,r,r)
    assert c[89,0]==7
    assert not np.isfinite(measure(x,a,c,r)[2][89,0])
def test_conflicting_price():
    a,b,e,r=setup()
    a[4][270]=0
    for v in b[:4]:v[270]*=2
    _,c,_=repair(a,b,e,e,r,r,r)
    assert not c.any()
def test_no_us_pair_from_future():
    a,b,e,r=setup()
    a[4][100:110]=0
    _,c=modify(a[:5],b,e,r,e[0])
    for k in b:k[106:]=0
    _,z=modify(a[:5],b,e,r,e[0])
    np.testing.assert_array_equal(c[:106],z[:106])
    assert c[100].min()==1
def test_us_suspicious_jump():
    a,b,e,r=setup()
    a[4][100]=0
    for k in b[:4]:k[100]*=2
    assert not calibrate(a[:5],b,good,lag)[0][100].any()
def test_us_split_avoid():
    a,b,e,r=setup()
    a[4][100]=0
    split=e[0].copy()
    split[100]=2
    _,c=modify(a[:5],b,e,r,split)
    assert not c.any()
def test_bad_venue():
    with pytest.raises(ValueError,match='venue'):
        extract('<title>IE00BK5BQT80</title><option selected>Tradegate</option>','IE00BK5BQT80','2023-12')
def test_threshold():
    a,b,e,r=setup()
    for k in a[:4]:k[:]=100.
    a[4][:]=10000.
    assert measure(a[:5],a,np.zeros_like(r),r)[1][20:].all()
@pytest.mark.parametrize('m',['USA','TR','EU'])
def test_daily(m):
    d=pd.read_csv(R/(m+'_days.csv'))
    assert d.date.is_unique and d.date.is_monotonic_increasing
    if m=='USA':
        assert d.prior.add(d.recovered).equals(d.valid)
        assert not (d.inside_left>d.inside).any()
    else:
        assert d.before_valid.add(d.filled).equals(d.after_valid)
        assert d.was_absent.add(d.was_zero).add(d.was_bad).equals(d.filled)
        assert (d.check>=d.after_clones).all()
def test_non_etf():
    tick=pd.read_parquet(P/'US_reference_filter.parquet')
    assert set(['GRAG','HAO','ESGL','TQQQ']).isdisjoint(tick.ticker)
def test_alerts():
    a=pd.read_parquet(P/'alerts.parquet')
    assert len(a)==948 and a.signal.nunique()==113
    assert (a.adv21_rebuilt[a.adv_volume_pass]>=1e6).all()
    assert not a.duplicated(['signal','isin']).any()
def test_xetra_reference():
    assert len(pd.read_csv(R/'db_months.csv'))==83
    assert pd.read_csv(R/'delta_dates.csv').files.sum()==57
    assert len(pd.read_csv(R/'TR_days.csv'))==1742
