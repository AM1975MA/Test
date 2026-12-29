from common import *
def roll_exposure(s,flags,n):
    # Before any exclusion, align to a trading-session index. Missing calendar dates are never imputed.
    k=s['isin']
    last=s.sid.where(flags).groupby(k,sort=False).ffill()
    return s.sid.sub(last).lt(n)
def xetra():
    d=days('EU')
    x=pl.scan_parquet(Q/'XETRA.parquet').select('date','isin','tr','split','dist','close','volume','ready','adv21','adj_original','source_code').sort(['isin','date']).collect().to_pandas()
    assert not x.duplicated(['date','isin']).any()
    x['sid']=d.get_indexer(x.date)
    assert (x.sid>=0).all()
    g=x.groupby('isin',sort=False)
    consecutive=g.sid.diff().eq(1)
    c=g.close.shift()
    a=g.adj_original.shift()
    err=((x.close+x.dist)/c-x.adj_original/a).abs().where(consecutive&x.close.gt(0)&c.gt(0)&a.gt(0)&x.adj_original.gt(0)&x.source_code.eq(0)&g.source_code.shift().eq(0))
    x['err']=err
    x['unknown']=x.dist.isna()|x.split.isna()
    x['paid']=x.dist.gt(0)
    x['anomaly']=err.gt(.0075)
    x['jump']=(x.close/c-1).abs().gt(.25)&consecutive&x.volume.gt(0)&g.volume.shift().gt(0)
    x['event_gap']=roll_exposure(x,x.unknown|x.anomaly|x['jump'],253)
    fi=pd.read_csv('scale.csv',parse_dates=['first_new_unit']).query("key=='IE00B3YLTY66'").iloc[0]
    scales=pd.read_csv('scale.csv',parse_dates=['first_new_unit'])
    cross=scales[scales.key.str.len().eq(12)].set_index('key')
    x['split_event']=x.date.eq(x['isin'].map(cross.first_new_unit))
    x['split_window']=roll_exposure(x,x.split_event,253)
    # Ex-post unit audit for a confirmed split, never a feature or input to ranking.
    u=x[x['isin'].eq(fi.key)].copy()
    assert u.split_event.sum()==1 and x.split_event.sum()==2
    old=u.date.lt(fi.first_new_unit)
    u['check_factor']=np.where(old,fi.factor,1.)
    u['nominal_close_candidate']=u.close*u.check_factor
    u['nominal_volume_candidate']=u.volume/u.check_factor
    u['whole_units']=u.nominal_volume_candidate.mod(1).eq(0)
    u['unit_warning']=np.where(old,'historical_scale_retrospective','new_scale')
    u['nominal_cash_turnover']=u.nominal_close_candidate*u.nominal_volume_candidate
    np.testing.assert_allclose(u.nominal_cash_turnover,u.close*u.volume,rtol=1e-12,equal_nan=True)
    u.to_parquet(P/'SPYI_audit.parquet',index=False)
    alt=x[x['isin'].eq('LU1681044720')].copy()
    alt['check_factor']=np.where(alt.date.lt('2022-09-28'),40.,1.)
    alt['nominal_close_candidate']=alt.close*alt.check_factor
    alt['nominal_volume_candidate']=alt.volume/alt.check_factor
    alt['whole_units']=alt.nominal_volume_candidate.mod(1).eq(0)
    alt['unit_warning']='audit_only'
    alt['nominal_cash_turnover']=alt.nominal_close_candidate*alt.nominal_volume_candidate
    np.testing.assert_allclose(alt.nominal_cash_turnover,alt.close*alt.volume,rtol=1e-12,equal_nan=True)
    alt.to_parquet(P/'540J_audit.parquet',index=False)
    y=x[x.date.ge(DAY)].copy()
    y['liquid']=y.adv21.ge(1e6)&y.volume.gt(0)
    assert not (y.ready&~y.liquid).any()
    # Full-key cross-source match. A match for one day is not a vintage.
    bars=pd.read_parquet(Q/'bins.parquet').rename(columns={'key':'isin','close':'px','volume':'qty'})
    bars.date=pd.to_datetime(bars.date)
    comp=bars.merge(y[['date','isin','tr','source_code','close','volume']],on=['date','isin'],validate='1:1')
    comp=comp[comp.source_code.eq(0)&comp.volume.gt(0)&comp.close.gt(0)].copy()
    comp['factor']=comp.px/comp.close
    comp['value_agrees']=(comp.factor*comp.qty/comp.volume-1).abs().lt(.005)
    comp['unit_mismatch']=comp.value_agrees&(comp.factor-1).abs().gt(.10)
    r=comp[comp.unit_mismatch].groupby(['isin','tr']).agg(n=('date','size'),median_ratio=('factor','median'),min_ratio=('factor','min'),max_ratio=('factor','max'))
    r.to_csv(P/'Xetra_units.csv')
    b=y.loc[y.unknown|y.paid|y.anomaly|y['jump']|y.split_event]
    b.to_parquet(P/'XETRA_events.parquet',index=False,compression='zstd')
    db=pd.read_parquet(Q/'db.parquet')
    db=db[db.currency.eq('EUR')&~db.conflict].copy()
    db['period']=pd.PeriodIndex(db.month,freq='M')+2
    db['pays']=db.income.isin(['Distribution','Distributing'])
    # Assign treatment only from earlier references, never using a future row.
    idx=pd.MultiIndex.from_arrays([y['isin'],y.date.dt.to_period('M')])
    y['potential_dist']=db.set_index(['key','period']).pays.reindex(idx,fill_value=False).to_numpy()
    y['missing_dividend_info']=y.potential_dist&y.unknown
    y['ready_sensitivity']=y.ready&~y.event_gap&~y.split_window
    y[['date','isin','tr','ready','event_gap','split_window','ready_sensitivity']].to_parquet(P/'XETRA_windows.parquet',index=False,compression='zstd')
    summaries={}
    for m,z,k in [('TR',y[y.tr],comp[comp.tr]),('EU',y,comp)]:
        day=z.groupby('date')[['ready','ready_sensitivity','paid','unknown','anomaly','liquid']].sum().reindex(d[d>=DAY],fill_value=0)
        day.index.name='date'
        day.to_csv(R/(m+'_days.csv'))
        np.testing.assert_array_equal(day.ready,pd.read_csv(S/(m+'_days.csv'))['check'])
        summaries[m]=dict(rows=len(z),unique=z['isin'].nunique(),unknown=z.unknown.sum(),candidate_distribution_unknown=z.missing_dividend_info.sum(),
          payments=z.paid.sum(),price_test=z.err.notna().sum(),discrepancy=z.anomaly.sum(),large_jump=z['jump'].sum(),
          split_in_source=z.split.dropna().ne(1).sum(),unmarked=z.split_event.sum(),median_ready=day.ready.median(),median_sensitive=day.ready_sensitivity.median(),
          ready_loss=(z.ready&~z.ready_sensitivity).sum(),intraday_matched=len(k),unit_alert_pairs=k.unit_mismatch.sum(),unit_alert_ids=k[k.unit_mismatch]['isin'].nunique())
    assert set(r.reset_index()['isin'])==set(cross.index)
    summaries['540J']=dict(pre_whole=int((alt.whole_units&alt.check_factor.eq(40)).sum()),pre_total=int(alt.check_factor.eq(40).sum()))
    summaries['SPYI']=dict(close_20=float(u.loc[u.date.eq('2026-02-20'),'close'].iloc[0]),close_23=float(u.loc[u.date.eq('2026-02-23'),'close'].iloc[0]),
       pre_whole=int((old&u.whole_units).sum()),pre_total=int(old.sum()),adv21=float(u.loc[u.split_event,'adv21'].iloc[0]))
    js('europe',summaries)
if __name__=='__main__':setup();xetra()
