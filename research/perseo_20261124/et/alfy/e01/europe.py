from collect import *
def review():
    t=pd.read_csv(D/'EU_77.csv',parse_dates=['administrative','day','first_report'])
    n=pd.read_csv('euro_notices.csv',parse_dates=['exchange_day'])
    q=pd.read_csv('euro_quotes.csv',parse_dates=['price_day'])
    x=t.merge(n,on='isin',how='left',validate='1:1').merge(q,on='isin',how='left',validate='1:1')
    assert set(n['isin']).issubset(x['isin']) and set(q['isin']).issubset(x['isin'])
    add=pd.read_csv('x_names.csv').set_index('isin')
    assert set(add.index).issubset(x.loc[x.name.isna(),'isin'])
    x['name']=x.name.combine_first(x['isin'].map(add.fund_name))
    x['supplement_name_source']=x['isin'].map(add.reference)
    x['candidate_day']=x.day.combine_first(x.exchange_day)
    x['source_notice']=x.document.combine_first(x.reference)
    x['conflict_day']=x.category.eq('review_date')|x.candidate_day.gt(x.administrative)
    x['last_scheduled']=x.candidate_day.where(~x.conflict_day)
    cal=days('EU')
    assert x.last_scheduled.dropna().isin(cal).all()
    x['difference_days']=(x.administrative-x.last_scheduled).dt.days
    x['indicative_only']=x.eur.where(x.eur.gt(0)&x.price_day.eq(x.last_scheduled))
    x['xetra_exit_certified']=False
    x['approved_for_model']=False
    # Public monthly EUR totals, distinct from the daily close times volume proxy.
    book=pd.read_parquet(Q/'db.parquet').rename(columns={'key':'isin'})
    b=book[book['isin'].isin(t['isin'])].copy()
    assert not b.duplicated(['isin','month']).any() and not b.conflict.any()
    label=b.sort_values('month').groupby('isin').last().name
    x['name']=x.name.combine_first(x['isin'].map(label))
    dates=cal[(cal>=DAY)&(cal<=END)]
    # Earliest reference date is used only to delimit this retrospective audit.
    reg=pd.read_parquet(B/'xeta.parquet')
    bounds=reg.groupby('isin')['first'].min()
    counts=reg.groupby('isin')['first'].nunique()
    x['first_xeta']=x['isin'].map(bounds)
    x['first_conflict']=x['isin'].map(counts).gt(1)
    pairs=pd.MultiIndex.from_product([x['isin'],dates],names=['isin','date']).to_frame(index=False)
    pairs=pairs.merge(x[['isin','first_xeta','administrative','last_scheduled']],on='isin',validate='m:1')
    m=pairs.date.dt.to_period('M')
    start=pd.Series(cal[cal.get_indexer(pairs.date)-20]).dt.to_period('M')
    assert (m.astype(int)-start.astype(int)).max()<=2
    b=b.set_index(['isin','month'])
    v=b.million_eur
    def val(p):return v.reindex(pd.MultiIndex.from_arrays([pairs['isin'],p.astype(str)])).reset_index(drop=True)
    total=val(m)+val(m-1).where(start<m,0)+val(m-2).where(start<m-1,0)
    pairs['book_upper_per_day_EUR']=total*1000000/21
    pairs=pairs[pairs.date.le(pairs.last_scheduled.combine_first(pairs.administrative))].copy()
    pairs=pairs[pairs.date.ge(pairs.first_xeta)|pairs.first_xeta.isna()].copy()
    pairs['low']=pairs.book_upper_per_day_EUR.lt(1000000)
    pairs['could_reach']=pairs.book_upper_per_day_EUR.ge(1000000)
    pairs['unknown']=pairs.book_upper_per_day_EUR.isna()
    pairs['hindsight_only']=True
    assert (pairs[['low','could_reach','unknown']].sum(axis=1)==1).all()
    # Do not assume a member before listing or use this diagnostic to remove it.
    pairs.to_parquet(P/'xetra_monthly_bounds.parquet',index=False)
    y=pairs.groupby('isin').agg(low=('low','sum'),could_reach=('could_reach','sum'),no_month=('unknown','sum'),max_upper=('book_upper_per_day_EUR','max'))
    x=x.join(y,on='isin')
    intraday=pd.read_parquet(Q/'XETA_exits.parquet').sort_values(['key','date'])
    intraday['sid']=cal.get_indexer(intraday.date)
    assert intraday.sid.ge(0).all() and not intraday.duplicated(['key','date']).any()
    intraday['value']=intraday.close*intraday.volume
    g=intraday.groupby('key',sort=False)
    intraday['adv21']=g.value.rolling(21,min_periods=21).mean().droplevel(0).where(g.sid.diff(20).eq(20))
    mx=intraday.groupby('key').adv21.max()
    x['max_2022_sample_adv21']=x['isin'].map(mx)
    last=x.set_index('isin').last_scheduled
    assert not intraday.date.eq(intraday.key.map(last)).any()
    last_sample=intraday.sort_values('date').groupby('key').tail(1).set_index('key')
    x['last_sample_close']=x['isin'].map(last_sample.close)
    x['same_sample_day']=x.price_day.eq(x.last_sample)&x.eur.gt(0)
    x['sample_diff_bps']=((x.eur/x.last_sample_close-1)*10000).where(x.same_sample_day)
    intraday.to_parquet(P/'sample_2022.parquet',index=False)
    x.to_csv(P/'XETRA_77.csv',index=False)
    x[['isin','name','administrative','last_scheduled','candidate_day','source_notice','price_day','eur','indicative_only','source','max_upper','could_reach','no_month','max_2022_sample_adv21']].to_csv(P/'EU_followup.csv',index=False)
    b.reset_index().to_parquet(P/'book_monthly.parquet',index=False)
    return dict(records=len(x),tr_overlap=x.tr.sum(),names=x.name.notna().sum(),with_monthly=x.max_upper.notna().sum(),
        monthly_rows=len(b),prior=x.day.count(),documented=x.candidate_day.count(),conflict=x.conflict_day.sum(),controlled_dates=x.last_scheduled.count(),missing_date=x.last_scheduled.isna().sum(),
        quotes=len(q),nonzero=q.eur.gt(0).sum(),matching=x.indicative_only.notna().sum(),prices_confirmed=0,
        low_observed=((x.could_reach==0)&x.low.gt(0)).sum(),potential=x.could_reach.gt(0).sum(),
        low_windows=pairs.low.sum(),potential_windows=pairs.could_reach.sum(),missing_windows=pairs.unknown.sum(),
        same_sample=x.same_sample_day.sum(),first_conflicts=x.first_conflict.sum(),sample_liquid=mx.ge(1e6).sum(),sample_with_adv=mx.count(),dated_before=x.difference_days.gt(0).sum(),reached=x.loc[x.could_reach.gt(0),'isin'].tolist())
if __name__=='__main__':setup();js('eu',review())
