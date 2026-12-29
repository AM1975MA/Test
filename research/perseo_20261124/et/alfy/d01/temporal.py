from common import *
def logbook():
    frames=[]
    for k in ('hist0','start_us','log_2019','logs_prior','logs_old','logs_old2'):
        rows=sql(k)
        if rows:frames.append(pd.DataFrame(rows))
    hist=pd.concat(frames,ignore_index=True).drop_duplicates('commit_hash')
    hist['session']=pd.to_datetime(hist.message.str.extract(r'^ohlcv (\d{4}-\d\d-\d\d) update$')[0],errors='coerce')
    hist['recorded']=pd.to_datetime(hist.date,format='mixed')
    hist=hist[hist.session.between(DAY,END)&hist.session.isin(days('USA'))].sort_values('recorded')
    hist=hist.drop_duplicates('session',keep='first')
    hist['lag_calendar']=(hist.recorded.dt.normalize()-hist.session).dt.days
    hist['known_at_certified']=False
    return hist[['session','recorded','commit_hash','lag_calendar','known_at_certified']]
def historical():
    log=logbook()
    log.to_csv(P/'USA_log.csv',index=False)
    obs=[]
    for dt in ['2023-12-05','2024-03-04','2025-03-18','2025-12-05','2026-09-22']:
        item=log[log.session.eq(dt)].iloc[0]
        path=W/('asof_'+dt)
        assert item.commit_hash in json.loads(path.read_text())['sql_query']
        orig=pd.DataFrame(sql('asof_'+dt))
        after=pd.DataFrame(sql('today_'+dt))
        a=orig.merge(after,on=['date','act_symbol'],validate='1:1',how='outer',suffixes=['_early','_current'])
        assert a.date.eq(dt).all() and len(a)==10
        variables=['open','high','low','close','volume']
        a['changed']=np.any([a[v+'_early'].astype(float).ne(a[v+'_current'].astype(float)) for v in variables],axis=0)
        a['commit_hash']=item.commit_hash
        obs.append(a)
    out=pd.concat(obs,ignore_index=True)
    for field in variables:
        out[field+'_bps']=(out[field+'_current'].astype(float)/out[field+'_early'].astype(float)-1)*1e4
    out.to_csv(P/'USA_pairs.csv',index=False)
    changes=out[[f+'_bps' for f in variables]]
    assert not changes.isna().any().any()
    assert changes.ne(0).any(axis=1).equals(out.changed)
    origin=primary_price(set(out.act_symbol),['close','volume'])
    origin.date=pd.to_datetime(origin.date)
    z=out.copy()
    z['date']=pd.to_datetime(z.date)
    z=z.rename(columns={'act_symbol':'key'})
    cal=days('USA')
    volume_bench=[]
    for row in z.itertuples():
        i=cal.get_loc(row.date)
        t=origin[origin.key.eq(row.key)].set_index('date').reindex(cal[i-20:i])
        if not (t.volume.gt(0)&t.close.gt(0)).all():continue
        prev=(t.volume*t.close).sum()
        # Holding days 1..20 fixed isolates only the mechanical impact of a revision on day 21.
        before=(prev+float(row.volume_early)*float(row.close_early))/21
        after=(prev+float(row.volume_current)*float(row.close_current))/21
        volume_bench.append((row.key,row.date,before,after))
    bench=pd.DataFrame(volume_bench,columns=['key','date','before','after'])
    bench.to_csv(P/'USA_ADV21_paired.csv',index=False)
    return dict(log_session_count=len(log),total_sessions=len(days('USA')[days('USA')>=DAY]),first=log.session.min(),last=log.session.max(),
        later_calendar_day=log.lag_calendar.gt(0).sum(),same_calendar_day=log.lag_calendar.eq(0).sum(),paired_rows=len(out),changed=out.changed.sum(),
       changes_by_field=changes.ne(0).sum().to_dict(),max_abs_bps=changes.abs().max().round(4).to_dict(),
       ADV21_measurable=len(bench),adv_switch=((bench.before>=C['adv_min'])!=(bench.after>=C['adv_min'])).sum())
def windows():
    # Keep both identifiers and investigate their simultaneous histories without stitching them into a return series.
    n=pd.read_csv(P/'USA_splits.csv',parse_dates=['date','effective'])
    selected=pl.scan_parquet(Q/'USA_research.parquet').select('ticker','date','open','close','volume','liquid_research','screen_research','adv21','source_code')
    u=selected.sort(['ticker','date']).collect().to_pandas()
    assert not u.duplicated(['ticker','date']).any()
    assert u.liquid_research.eq(u.screen_research&u.adv21.ge(1e6)).all()
    pairs=[]
    for old,new,day,ratio in [('LOWC','NZAC','2022-04-22',4.),('NUSI','QQQH','2025-02-21',.5)]:
        k=u[u.ticker.eq(old)].merge(u[u.ticker.eq(new)],on='date',suffixes=['_old','_new'],validate='1:1')
        k=k[k.date.lt(day)&k.close_old.gt(0)&k.close_new.gt(0)&k.volume_old.gt(0)&k.volume_new.gt(0)].copy()
        k['ratio']=ratio
        k['agreement']=(k.close_old/k.close_new/ratio-1).abs().lt(.002)
        k['after_effective']=day
        pairs.append(k)
    match=pd.concat(pairs,ignore_index=True)
    match.to_parquet(P/'USA_aliases.parquet',index=False)
    # Sensitivity only. No rejection based on a later return, no approval for modeling.
    cal=days('USA')
    u['sid']=cal.get_indexer(u.date)
    assert u.sid.ge(0).all()
    actions=n.loc[n.status.ne('wrong_date'),['key','date']].drop_duplicates()
    codes=cal.get_indexer(actions.date)
    actions=actions.assign(sid=codes).query('sid>=0')
    j=u[['ticker','sid']].rename(columns={'ticker':'key'}).sort_values('sid').reset_index(names='id')
    v=pd.merge_asof(j,actions.sort_values('sid').assign(event=actions.sort_values('sid').sid),on='sid',by='key',direction='backward',allow_exact_matches=True)
    v=v.sort_values('id')
    u['split_in_21']=(v.sid-v.event).lt(21).to_numpy()
    u['split_in_253']=(v.sid-v.event).lt(253).to_numpy()
    u=u[u.date.ge(DAY)].copy()
    u['liquid_clean_21']=u.liquid_research&~u.split_in_21
    u['liquid_clean_253']=u.liquid_research&~u.split_in_253
    d=u.groupby('date')[['liquid_research','liquid_clean_21','liquid_clean_253']].sum()
    d.to_csv(R/'USA_days.csv')
    np.testing.assert_array_equal(d.liquid_research,pd.read_csv(S/'US_filtered.csv').liquid_research)
    u.loc[u.split_in_253,['date','ticker','split_in_21','split_in_253','liquid_research']].to_parquet(P/'USA_event_windows.parquet',index=False,compression='zstd')
    return dict(aliases_overlapping=len(match),aliases_close_match=match.agreement.sum(),median_liquid=d.liquid_research.median(),
          without_21=d.liquid_clean_21.median(),without_253=d.liquid_clean_253.median(),
          window_21_removed=(d.liquid_research-d.liquid_clean_21).sum(),window_253_removed=(d.liquid_research-d.liquid_clean_253).sum())
def metadata():
    signed={}
    for m in ['TR','EU','USA']:
        path=Q/('USA_research.parquet' if m=='USA' else 'XETRA.parquet')
        fields=pl.read_parquet_schema(path)
        keys=['known_at','revision_id']
        signed[m]={'missing':[k for k in keys if k not in fields],'certified':0}
    return signed
if __name__=='__main__':
    setup()
    js('temporal',dict(history=historical(),metadata=metadata(),USA=windows()))
