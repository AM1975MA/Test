from common import *
def sources():
    h=pd.read_parquet(B/'sec_reports.parquet').rename(columns={'FUND_TICKER_SYMBOL':'key'})
    h=h[h.key.ne('')].copy()
    f=pd.read_parquet(B/'sec_terminations.parquet')
    f=f[f.month.between(DAY.replace(day=1),END)].sort_values('FILING_DATE')
    term=f.drop_duplicates('SERIES_ID').copy()
    term['month_conflict']=term.SERIES_ID.isin(f.groupby('SERIES_ID').month.nunique().loc[lambda a:a>1].index)
    term['ambiguous_symbol']=False
    pairs=h[['SERIES_ID','key']].drop_duplicates()
    one=pairs[~pairs.duplicated('key',keep=False)]
    simple=one[~one.duplicated('SERIES_ID',keep=False)]
    return h,term,pairs,simple
def us():
    h,term,pairs,simple=sources()
    t=term.merge(simple,on='SERIES_ID',how='left',validate='1:1')
    t['ambiguous_symbol']=t.key.isna()
    p=pd.read_csv('priority.csv',parse_dates=['day','announced','settled'])
    p=p.rename(columns={'settled':'settlement_day','cash':'official_settlement'})
    a=pd.concat([announcements(),p],ignore_index=True).merge(simple,on='key',how='left',validate='m:1')
    t['last_report_period']=t.SERIES_ID.map(h.groupby('SERIES_ID').REPORT_ENDING_PERIOD.max())
    t['later_report']=t.last_report_period.gt(t.month+pd.DateOffset(months=12))
    t['review_identity']=t.later_report|t.month_conflict
    assert not a.duplicated(['key','day']).any()
    a['aligned_month']=a.day.dt.to_period('M').eq(a.SERIES_ID.map(t.set_index('SERIES_ID').month).dt.to_period('M'))
    a['strict_day']=~a.kind.isin(['estimated','estimated_merger','session_before_merger'])
    a['aligned_month']&=a.strict_day&~a.SERIES_ID.isin(t.loc[t.review_identity,'SERIES_ID'])
    # Closing records are investigated even when SEC linkage fails. Never promote an issuer event by ticker alone.
    px=primary_price(set(a.key)|set(t.key.dropna()),['open','high','low','close','volume'])
    extra=[v for path in W.glob('exit_*') for v in sql(path.name)]
    if extra:
        new=pd.DataFrame(extra).rename(columns={'act_symbol':'key'})
        new.date=pd.to_datetime(new.date)
        new=new.astype({k:'float64' for k in ['open','high','low','close','volume']})
        px=pd.concat([px,new],ignore_index=True)
    probe=pd.DataFrame(sql('prio_checks')).rename(columns={'act_symbol':'key'})
    if not probe.empty:
        probe.date=pd.to_datetime(probe.date)
        probe=probe.astype({k:'float64' for k in ['open','high','low','close','volume']})
        probe=probe.merge(px[['date','key']],on=['date','key'],how='left',indicator=True,validate='1:1')
        px=pd.concat([px,probe[probe._merge.eq('left_only')].drop(columns='_merge')],ignore_index=True)
    px=px[px.date.between('2019-01-01',END)&px.volume.gt(0)&px.low.gt(0)&px.high.ge(px[['open','close']].max(axis=1))&
         px.low.le(px[['open','close']].min(axis=1))&px.date.isin(days('USA'))].copy()
    assert not px.duplicated(['date','key']).any()
    a=a.merge(px[['date','key','close','volume']].rename(columns={'date':'day','close':'archive_last'}),how='left',validate='1:1')
    a['difference_bps']=(a.archive_last/a.official_close-1)*1e4
    a['close_match']=a.difference_bps.abs().lt(15)
    a['evidenced_last_price']=a.official_close.combine_first(a.archive_last)
    a['quality']=np.select([a.official_close.notna(),a.archive_last.notna()],['issuer_close','scheduled_with_quote'],default='scheduled_only')
    a.loc[~a.strict_day,'quality']='estimated_or_derived'
    a.loc[a.kind.eq('merger')&a.archive_last.notna(),'quality']='merger_with_quote'
    a['eligible_reconstruction']=a.aligned_month&a.evidenced_last_price.notna()
    a['known_at_decision']=False
    a.to_csv(P/'USA_terminal.csv',index=False)
    # Diagnostic joining after the fact. Retain the complete population including unresolved symbols.
    ok=a[a.aligned_month].dropna(subset=['SERIES_ID'])
    assert ok.SERIES_ID.is_unique
    t=t.merge(ok[['SERIES_ID','key','day','quality','evidenced_last_price']],how='left',validate='1:1')
    t['nominal_end_bound']=t.month+pd.offsets.MonthEnd()
    t['in_previous_catalogue']=t.key.isin(series())
    t['limit']=t.day.combine_first(t.nominal_end_bound)
    candidates=px.merge(t[['key','SERIES_ID','limit']].dropna(),on='key',validate='m:1')
    candidates=candidates[candidates.date.le(candidates.limit)].sort_values(['key','date'])
    stats=candidates.groupby('SERIES_ID').agg(observed_from=('date','min'),observed_until=('date','max'),days=('date','size'))
    t=t.join(stats,on='SERIES_ID')
    t.to_csv(P/'USA_899.csv',index=False)
    candidates['verified_last_day']=candidates.date.eq(candidates.SERIES_ID.map(ok.set_index('SERIES_ID').day))
    candidates.drop(columns='limit').to_parquet(P/'USA_exit_history.parquet',index=False,compression='zstd')
    assert len(t)==899
    return dict(registered=len(t),unambiguous_link=t.key.notna().sum(),any_trade=t.days.notna().sum(),
       outside_01C=(~t.in_previous_catalogue&t.days.notna()).sum(),historical_rows=len(candidates),
       directly_priced=a.official_close.notna().sum(),cash_settlement=a.official_settlement.notna().sum(),
       paired_issuer_archive=(a.official_close.notna()&a.archive_last.notna()).sum(),close_match=a.close_match.sum(),
       notices_with_date=len(a),observed_with_notice=a.evidenced_last_price.notna().sum(),
       exact_month_with_notice=t.day.notna().sum(),month_and_price=t.evidenced_last_price.notna().sum(),
       later_reports=t.later_report.sum(),strict_days=a.strict_day.sum(),
       pending_899=t.evidenced_last_price.isna().sum(),ambiguous_dates=t.month_conflict.sum())
def eu():
    x=pd.read_parquet(B/'xeta.parquet')
    ended=x[x.termination.between(DAY,END)]
    t=ended.groupby('isin').agg(administrative=('termination','min'),first_report=('snapshot','min'),reports=('termination','nunique'))
    tr=set(pd.read_parquet(B/'TR_series.parquet').index)
    db=pd.read_parquet(Q/'db.parquet')
    f=db[(db.currency=='EUR')&~db.conflict].sort_values('period_end')
    t=t.join(f.groupby('key').last()[['name','ticker','period_end']])
    t['tr']=t.index.isin(tr)
    t=t.join(pd.read_csv('exits.csv',parse_dates=['day','announced']).query('market=="XETRA"').set_index('key'))
    p=pd.read_parquet(Q/'XETA_exits.parquet')
    t=t.join(p.groupby('key').agg(last_sample=('date','max'),volume_rows=('date','size')))
    t['difference_days']=(t.administrative-t.day).dt.days
    t['has_exact_price']=t.day.notna()&t.day.eq(t.last_sample)
    t['late_notice']=t.first_report.gt(t.administrative)
    assert len(t)==77 and (t.loc[t.day.notna(),'last_sample'].dropna()<pd.Timestamp('2023-01-01')).all()
    log=pd.read_csv(P/'exit_log.csv')
    assert set(log.key)==set(t.index)
    assert not log.bars.sum()
    t.to_csv(P/'EU_77.csv')
    state=x[x.observed_active]
    old=state.groupby('isin').snapshot.max()
    old=old[old.lt(x.snapshot.max())]
    hist=pd.DataFrame({'last_active_snapshot':old,'dated_exit':old.index.isin(t.index),'tr':old.index.isin(tr)})
    hist.to_csv(P/'EU_former.csv')
    return dict(registered=len(t),TR_overlap=int(t.tr.sum()),TR_absent_last_snapshot=hist.tr.sum(),
        outside_most_recent=len(old),reported_after_termination=t.late_notice.sum(),any_trade=t.last_sample.notna().sum(),
        issuer_last_day=t.day.notna().sum(),wrong_venue=int(log.status.eq('venue').sum()),no_profile=log.status.eq('no_profile').sum(),
        after_issuer_date=t.difference_days.gt(0).sum(),exact_price=t.has_exact_price.sum(),unknown_price=(~t.has_exact_price).sum())
if __name__=='__main__':
    setup()
    js('exits',dict(USA=us(),XETRA=eu()))
