import numpy as np,pandas as pd,pytest
from pathlib import Path
from asof_d import version_at
from gate_d import release,read
P=Path('private')
R=Path('results')
def example():
    return pd.DataFrame({'key':['X','X','Y'],'date':pd.to_datetime(['2024-01-03']*3),
      'known_at':pd.to_datetime(['2024-01-03 16:00','2024-01-05 13:15','2024-01-04 10:00'],utc=True),
      'revision_id':[1,2,1],'close':[10.,99.,17.]})
def test_period_cut():
    v=example()
    t='2024-01-03 17:00+01:00'
    a=version_at(v,t,['key'])
    v.loc[1,'close']=-999
    assert a.equals(version_at(v,t,['key'])) and a.close.tolist()==[10]
    assert a.equals(version_at(v.iloc[:1],t,['key']))
def test_revised():
    assert version_at(example(),'2024-01-05 16:00Z',['key']).set_index('key').at['X','close']==99
@pytest.mark.parametrize('field',['known_at','revision_id'])
def test_meta(field):
    with pytest.raises(ValueError):version_at(example().drop(columns=field),'2024-01-03 16:00Z',['key'])
def test_time():
    with pytest.raises(ValueError):version_at(example(),'2024-01-03 16:00',['key'])
def test_tie():
    v=example()
    v.loc[1,'known_at']=v.loc[0,'known_at']
    with pytest.raises(ValueError):version_at(v,'2024-01-06 12:00Z',['key'])
def test_missing():
    v=example()
    v.loc[0,'known_at']=pd.NaT
    assert version_at(v,'2024-01-03 22:00Z',['key']).empty
def test_future_date():
    v=example()
    v.loc[0,'date']=pd.Timestamp('2024-01-04')
    assert version_at(v,'2024-01-03 22:00Z',['key']).empty
def test_gate_partial():
    assert not release({}) and not release({k:{} for k in ['TR','EU','USA']})
@pytest.mark.parametrize('market',['TR','USA','EU'])
def test_gate(market):
    g={m:dict.fromkeys(['versions','exits','cash','splits'],'PASS') for m in ['TR','USA','EU']}
    assert release(g)
    g[market]['cash']='RETROSPECTIVE'
    assert not release(g)
def test_vintage():
    q=pd.read_csv(P/'USA_pairs.csv')
    assert len(q)==50 and not q.duplicated(['act_symbol','date']).any()
    assert q.close_current.eq(q.close_early).all() and q.volume_current.ne(q.volume_early).sum()==4
    b=pd.read_csv(P/'USA_ADV21_paired.csv')
    assert len(b)==40 and b.before.ge(1e6).equals(b.after.ge(1e6))
def test_no_actual_t():
    assert not pd.read_csv(P/'USA_log.csv').known_at_certified.any()
    assert not pd.read_parquet(P/'USA_cash.parquet',columns=['known_at_decision']).known_at_decision.any()
def test_div():
    a=pd.read_csv(P/'cash_83.csv')
    assert len(a)==83 and a.issuer_ok.all() and not a.duplicated(['key','date']).any()
    np.testing.assert_allclose(a.reviewed_cash,a.amount_issuer,atol=1e-8)
    b=pd.read_parquet(P/'USA_cash.parquet')
    assert b.loc[b.conflict.eq(True),'research_amount'].notna().sum()==83
    assert not b.duplicated(['key','date']).any()
def test_mtum():
    b=pd.read_parquet(P/'USA_cash.parquet')
    q=b[b.key.eq('MTUM')&b.post_cutoff_scale.eq(True)]
    assert len(q)==27 and q.date.lt('2026-11-05').all()
    np.testing.assert_allclose(q.research_amount,q.amount_issuer.combine_first(q.market))
def test_splits():
    s=pd.read_csv(P/'USA_splits.csv')
    z=s[s.source.eq('01C_pending')]
    assert len(z)==128 and z.split_plausible_raw_pair.isna().sum()==20
    assert z.status.isin(['confirmed','wrong_date','different_instrument','not_ETF']).all()
    assert not s.apply_to_nominal_automatically.any()
    assert s.source.eq('new').sum()==51
    assert not s.duplicated(['date','key']).any()
@pytest.mark.parametrize('key,day',[('DRIP','2022-03-28'),('SMH','2023-05-05'),('HDRO','2024-10-07'),('DSI','2020-12-07'),('NVDS','2023-08-15')])
def test_one_event(key,day):
    q=pd.read_csv(P/'split_prices.csv')
    assert (q.key.eq(key)&q.effective.eq(day)).sum()==1
    assert not q.duplicated(['key','effective']).any()
@pytest.mark.parametrize('code,scale',[('SPYI',25),('540J',40)])
def test_nominal(code,scale):
    s=pd.read_parquet(P/(code+'_audit.parquet'))
    assert s.split_event.sum()==1 and s.check_factor.max()==scale
    assert s[s.check_factor.eq(scale)].whole_units.all()
    np.testing.assert_allclose(s.nominal_cash_turnover,s.close*s.volume,equal_nan=True)
def test_usa_exits():
    a=pd.read_csv(P/'USA_899.csv')
    assert len(a)==899 and a.SERIES_ID.is_unique
    assert a.loc[a.day.isna(),'evidenced_last_price'].isna().all()
    z=pd.read_csv(P/'USA_terminal.csv')
    assert z.official_close.notna().sum()==85 and not z.known_at_decision.any()
    assert z.loc[z.official_close.notna(),'evidenced_last_price'].equals(z.official_close.dropna())
def test_eu_exits():
    a=pd.read_csv(P/'EU_77.csv')
    assert a['isin'].is_unique and len(a)==77 and not a.has_exact_price.any()
    assert a.day.notna().sum()==6 and a.difference_days.dropna().gt(0).all()
def test_xetra_subset():
    a=pd.read_parquet(P/'XETRA_windows.parquet')
    assert not (a.ready_sensitivity&~a.ready).any()
    assert not a.loc[a.split_window|a.event_gap,'ready_sensitivity'].any()
    assert not a.duplicated(['isin','date']).any()
@pytest.mark.parametrize('m',['USA','TR','EU'])
def test_sessions(m):
    q=pd.read_csv(R/(m+'_days.csv'))
    assert len(q)==(1718 if m=='USA' else 1742) and q.date.is_unique and q.date.is_monotonic_increasing
    assert q.date.iloc[0]=='2020-01-02' and q.date.iloc[-1]=='2026-11-02'
    assert (q.liquid_clean_253<=q.liquid_clean_21).all() if m=='USA' else (q.ready_sensitivity<=q.ready).all()

@pytest.mark.parametrize('market,rows,actions',[('XETRA',3204562,2),('USA',4652216,126)])
def test_export(market,rows,actions):
    import polars as pl
    f=pl.scan_parquet(P/(market+'_research_D.parquet'))
    assert f.select(pl.len(),pl.col('approved_for_model').fill_null(True).sum(),pl.col('confirmed_factor').count()).collect().row(0)==(rows,0,actions)
    if market=='XETRA':
        z=f.filter(pl.col('confirmed_factor').is_not_null()).select('isin','tr','confirmed_factor').collect()
        assert z['tr'].all() and set(z['confirmed_factor'])=={25,40}
    else:
        z=f.filter(pl.col('action_review')=='wrong_date').select('confirmed_factor').collect()
        assert z.height==z['confirmed_factor'].null_count()==19
def test_corrections_export():
    import polars as pl
    f=pl.scan_parquet(P/'USA_research_D.parquet')
    a=pl.read_csv(P/'cash_83.csv',columns=['date','key','reviewed_cash'],try_parse_dates=True).rename({'key':'ticker'})
    b=f.filter(pl.col('cash_research_D').is_not_null()).select(pl.col('date').cast(pl.Date),'ticker','cash_research_D').collect()
    q=a.join(b,on=['date','ticker'],how='inner',validate='1:1')
    assert q.height==83
    np.testing.assert_allclose(q['reviewed_cash'],q['cash_research_D'],atol=1e-8)

def test_no_false_exit():
    a=pd.read_csv(P/'USA_exit_priority.csv')
    assert a.later_report.sum()==17 and a.loc[a.review_identity,'evidenced_last_price'].isna().all()
    assert a.loc[a.key.isin(['IEI','TLT','SGOV']),'later_report'].sum()==3
    assert a.loc[a.priority,'long_days'].gt(0).all() and (a.priority&a.outside).sum()==9
    assert a.evidenced_last_price.count()==99 and a.priority.sum()==36

def test_terminal_basis():
    z=pd.read_csv(P/'USA_terminal.csv').set_index('key')
    assert not z.loc[~z.strict_day,'eligible_reconstruction'].any()
    assert z.loc['CYA','archive_last']==.5093
    assert z.loc['HCOM','archive_last']!=z.loc['HCOM','official_settlement']
    assert z.loc['CLSA','successor']=='CLSM' and z.loc['CLSA','ratio']==.958366228
    assert not z.loc['RESI','eligible_reconstruction']
    assert (z.loc[z.eligible_reconstruction,'quality']=='merger_with_quote').sum()==4
    a=pd.read_parquet(P/'USA_exit_history.parquet',columns=['date','key'])
    assert not a.duplicated().any() and len(a)==466270

def test_coverage_counts():
    q=read('exposure')
    assert q['outside']['long_days']==18 and q['outside_unpriced']['long_days']==9
    assert q['EU']['gap_and_ready']==q['TR']['gap_and_ready']==0
    assert pd.read_csv(R/'US_by_year.csv').end.sum()==read('exits')['USA']['month_and_price']
