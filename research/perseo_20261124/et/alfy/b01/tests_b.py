from diagnose import *
import pytest
from src.noise import simulate
from src.pipeline import panel,section,outcomes
from src.validation import folds
from src.targets import forward
from src.gates import require

def test_freeze_and_adv():
    require()
    assert C['adv_min']==1_000_000 and C['clone_corr']==.98
    assert C['horizons']==[5,21]

def test_asof_us():
    d=pd.date_range('2021-01-01',periods=8)
    h=pd.DataFrame({'FUND_TICKER_SYMBOL':['A','B','A','B','C','D','E'],
         'SERIES_ID':['1','2','X','2','3','3','4'],'FILING_DATE':d[[0,0,4,5,0,3,0]],
         'IS_MULTI_INVERSE_INDEX':['','','','Y','','','']})
    e=pd.DataFrame({'SERIES_ID':['4'],'FILING_DATE':[d[4]]})
    z=asof_us(d,pd.Index(['A','B','C','E']),h,e)
    assert not z[0].any()
    assert z[1].all() and z[3].all()
    assert not z[4,2] and z[4,0] and z[4,3] and not z[5,3]
    assert not z[5,0] and z[5,1] and not z[6,1]

@pytest.mark.parametrize('day',['2020-07-14','2023-12-05','2025-10-24','2026-03-06'])
def test_publication_prefix(day):
    cut=pd.Timestamp(day)
    h=pd.read_parquet(P/'sec_reports.parquet');end=pd.read_parquet(P/'sec_terminations.parquet')
    s=pd.Index(h.loc[h.FUND_TICKER_SYMBOL.ne(''),'FUND_TICKER_SYMBOL'].unique())
    d=pd.date_range(cut-pd.Timedelta(days=34),cut)
    original=asof_us(d,s,h,end)
    after=asof_us(d,s,h[h.FILING_DATE<=cut],end[end.FILING_DATE<=cut])
    np.testing.assert_array_equal(original,after)
    q=pd.read_parquet(P/'xeta.parquet')
    ids=pd.Index(q['isin'].unique())
    a=asof_eu(d,ids,q)
    b=asof_eu(d,ids,q[q.snapshot<=cut])
    np.testing.assert_array_equal(a,b)

def test_synthetic_detect():
    # A revision ascribed to the old date instead of the release date must fail.
    p=simulate(1337,604,24)
    a=panel(p)
    p['close'][424]*=1.2
    p['high'][424]*=1.21
    b=panel(p)
    assert not np.array_equal(a[1]['mom5'][424],b[1]['mom5'][424])
    np.testing.assert_allclose(a[1]['mom5'][:424],b[1]['mom5'][:424],equal_nan=True)

def test_trading_calendar_missing():
    # An unobserved quote does not shorten H or produce a synthetic volume.
    p=simulate(94,500,10)
    p['open'][306,0]=np.nan
    a=panel(p)
    assert np.isnan(forward(a[0],300,5,[0])[0])
    assert np.isclose(forward(a[0],300,21,[0])[0],p['open'][322,0]/p['open'][301,0]-1)
    assert np.isnan(a[2][306:327,0]).all()

def test_actions():
    # No entitlement on buying ex-date. A 2:1 split and distribution during holding.
    p=simulate(68,550,10)
    p['cash_dividend'][301,0]=80.
    p['split_ratio'][303,0]=2.
    p['cash_dividend'][304,0]=1.25
    p['status'][305,0]='DELISTED'
    a=panel(p)
    want=2*(p['close'][304,0]+1.25)/p['open'][301,0]-1
    assert np.isclose(forward(a[0],300,5,[0])[0],want)

def test_threshold_and_zero():
    a=[np.full((300,3),100.) for i in range(8)]
    a[4][:]=10000.
    a[4][270,1]=0.
    a[4][270,2]=np.nan
    a[6][:]=1.;a[7][:]=0.
    z=indicators(a)
    assert z['liquid'][270,0] and z['adv'][270,0]==1e6
    assert z['adv'][271,1]<1e6 and np.isfinite(z['adv'][271,1])
    assert np.isnan(z['adv'][271,2]) and z['liquid'][291].all()

def test_stale_venue():
    days=pd.date_range('2026-01-01',periods=11)
    r=pd.DataFrame(dict(snapshot=[days[0]],isin=['A'],observed_active=[True]))
    ok=asof_eu(days,pd.Index(['A','B']),r)
    assert not ok[:,1].any() and not ok[0,0] and ok[1:8,0].all() and not ok[8:,0].any()

@pytest.mark.parametrize('market',['TR','USA','EU'])
def test_output_integrity(market):
    x=pd.read_csv('results/'+market+'_daily.csv')
    y=pd.read_parquet(P/(market+'_series.parquet'))
    assert x.date.is_unique and x.date.is_monotonic_increasing
    assert (x.after_clones<=x.check).all() and (x.check<=x.ref_liquid).all()
    assert (x.ref_liquid<=x.liquid).all() and (x.liquid<=x.observed).all()
    assert (x['check']<=x.valid_events).all()
    for k in ['liquid','observed','strict','check','split'+'s','dividends','mismatch']:
        assert int(x[k].sum())==int(y[k].sum())

def test_impacts():
    t=pd.read_parquet(P/'TR_948.parquet')
    assert len(t)==948 and t.signal.nunique()==113
    assert not t.duplicated(['signal','isin']).any()
    assert (t.source_adv[t.category_strict=='still_above']>=1e6).all()
    assert (t.source_adv[t.category_with_zero=='below']<1e6).all()

def test_market_separation():
    for h in C['horizons']:
        for fit,te in folds(h,1718):
            assert fit[-1]+1+h+h<te[0]
            assert np.all(np.diff(fit)==h)

def test_correlated_source_is_not_confirmation():
    ft=pd.read_parquet(P/'ft_948.parquet')
    a=pd.read_parquet(P/'TR_948.parquet')
    assert set(zip(ft.signal,ft['isin']))==set(zip(a.signal,a['isin']))
    same=ft.category_with_zero.eq('today_zero')
    assert same.sum()==399 and (ft.other_volume[same]==0).all()
    assert (ft.volume_ft[same]>0).all()
    assert ((ft.adv_ft>=C['adv_min'])&(ft.volume_ft>0)).sum()==944

@pytest.mark.parametrize('market',['TR','EU'])
def test_sensitivity_only(market):
    z=pd.read_csv('results/'+market+'_coverage.csv')
    x=pd.read_csv('results/'+market+'_daily.csv')
    assert z.date.equals(x.date) and z.screened.equals(x.check)
    assert (z.zero_close_sensitivity>=z.screened).all()
    assert (z.zero_close_sensitivity<=x.ref_liquid).all()

def test_no_backdating_or_substitution():
    q=pd.read_parquet(P/'TR_948.parquet')
    assert (q.signal<'2021-12-16').sum()==21
    a=q[q.signal>='2021-12-16']
    assert a.category_with_zero.eq('still_above').sum()==40
    assert a.category_with_zero.eq('today_zero').sum()==399
    assert (q.original_adv>=C['adv_min']).all()

def test_reconciliation():
    d=pd.read_csv('results/reconciliation.csv').set_index('universe')
    p=pd.read_csv('results/quality.csv').set_index('universe')
    old=pd.read_csv('../results/01_audit.csv').set_index('universe')
    for m in ['TR','USA','EU']:
        assert d.loc[m,'corrections_with_later_anchor']==old.loc[m,'later_anchor']
        assert d.loc[m,'overlap']+d.loc[m,'new_keys']==p.loc[m,'inventory']
        assert d.loc[m,'different_close_1bp']<=d.loc[m,'comparable_positive_volume']
