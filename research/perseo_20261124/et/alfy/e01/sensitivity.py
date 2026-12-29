from collect import *
def june():
    s=pd.read_csv(P/'June_summary.csv',parse_dates=['date'])
    cut=pd.Timestamp('2024-06-28')
    q=pd.read_parquet(B/'sec_reports.parquet').sort_values(['usable_after','ACCESSION_NUMBER'])
    q=q[q.usable_after.le(cut)&q.FUND_TICKER_SYMBOL.isin(s.ticker)]
    assert q.groupby('FUND_TICKER_SYMBOL').SERIES_ID.nunique().max()==1
    listing=q.groupby('FUND_TICKER_SYMBOL').tail(1).set_index('FUND_TICKER_SYMBOL')[['SERIES_ID','FUND_EXCHANGE','usable_after']]
    old=pl.scan_parquet(D/'USA_research_D.parquet').filter(pl.col('date')==cut).filter(pl.col('ticker').is_in(s.ticker)).select('ticker','close','volume','adv21','screen_research','liquid_research').collect().to_pandas()
    t=s.join(listing,on='ticker').merge(old,on='ticker',validate='1:1')
    t['nasdaq']=t.FUND_EXCHANGE.isin(['XNMS','XNAS'])
    t['large']=t.adv_then.lt(t.adv_now*.5)
    t['changed_from_panel']=t.screen_research&t.complete&(t.liquid_research!=t.screen_then)
    t.to_csv(P/'June_listings.csv',index=False)
    t.groupby('nasdaq')[['complete','large','switch','screen_now','screen_then','changed_from_panel']].sum().to_csv(R/'June_listings.csv')
    return dict(n=len(t),nasdaq=t.nasdaq.sum(),large=t.large.sum(),nasdaq_large=(t.nasdaq&t.large).sum(),panel=t.liquid_research.sum(),original=t.screen_then.sum(),latest=t.screen_now.sum(),panel_switch=t.changed_from_panel.sum())
def split():
    a=pd.read_parquet(P/'unit_observations.parquet')
    b=pd.read_csv(P/'split_units.csv',parse_dates=['effective'])
    p=a.pivot(index='id',columns='lag',values='price_ratio')
    b['day_jump_ratio']=p[-1]/p[0]/b.confirmed_factor
    b['early_change']=((p[-1]/p[-2]/b.confirmed_factor-1).abs()<=.002)&((p[-1]/p[-2]-1).abs()>.1)
    b['status']=np.select([b.early_change,~b.raw_first_day,~b.audit_pass],['mixed_before','no_raw_first_day','quantity_or_value'],default='paired')
    f=pl.scan_parquet(D/'USA_research_D.parquet').filter(pl.col('ticker').is_in(sorted(set(b.key)|set(b.after_key)|set(b.before_key)))).select(
        'ticker','date','source_code','close','volume','screen_research','liquid_research','adv21').collect().to_pandas()
    f['sid']=days('USA').get_indexer(f.date)
    s=b[['key','effective','status','early_change','after_key']].rename(columns={'after_key':'ticker'})
    tt=f.merge(s,on='ticker')
    tt['distance']=tt.sid-days('USA').get_indexer(tt.effective)
    tt=tt[tt.distance.between(-1,251)].copy()
    alerts=tt[tt.status.ne('paired')].drop_duplicates(['ticker','date'])
    mixed=tt[tt.early_change&tt.distance.eq(-1)]
    # Nominal observations with the published ratio on the effective day only.
    v=a.sort_values(['id','lag']).copy()
    v['before_raw']=v.groupby('id').close_raw.shift()
    v['before_01D']=v.groupby('id').close.shift()
    factor=v.confirmed_factor.where(v.lag.eq(0),1.)
    v['return_by_units']=v.close_raw*factor/v.before_raw-1
    v['unadjusted_panel_change']=v.close/v.before_01D-1
    v['approved_for_model']=False
    v['usable_scale']=v.id.map(b.status).eq('paired')&v.valid
    v['nominal_research_close']=v.close_raw.where(v.usable_scale)
    v['nominal_research_volume']=v.volume_raw.where(v.usable_scale)
    v['return_by_units']=v.return_by_units.where(v.usable_scale&v.groupby('id').usable_scale.shift(fill_value=False))
    v.to_parquet(P/'scale_checks.parquet',index=False)
    z=v[v.lag.eq(-1)].set_index('id')
    b['close_change_01D']=z.unadjusted_panel_change
    b['close_change_market']=z.close_raw/z.before_raw-1
    b['prior_liquid']=z.liquid_research.eq(True)
    b.to_csv(P/'actions_E.csv',index=False)
    f['alias_outside']=False
    for old,new,day in [('LOWC','NZAC','2022-04-22'),('NUSI','QQQH','2025-02-21')]:
        f['alias_outside']|=(f.ticker.eq(old)&f.date.ge(day))|(f.ticker.eq(new)&f.date.lt(day))
    f[f.alias_outside].to_parquet(P/'alias_exclusions.parquet',index=False)
    return dict(status=b.status.value_counts().to_dict(),prior_mixed_liquid=mixed.liquid_research.sum(),
        illusory=(b.early_change&b.close_change_01D.abs().gt(.25)&b.close_change_market.abs().lt(.25)).sum(),
        exposures=alerts.liquid_research.sum(),liquid_assets=alerts[alerts.liquid_research].ticker.nunique(),
        mixed_exposure=tt[tt.early_change&tt.liquid_research].drop_duplicates(['ticker','date']).shape[0],
        outside_alias=f.alias_outside.sum(),alias_liquid=f[f.alias_outside].liquid_research.sum())
if __name__=='__main__':setup();js('sensitivity',dict(june=june(),scale=split()))
