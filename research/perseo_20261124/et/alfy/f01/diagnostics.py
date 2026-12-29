from panel_f import *
def split():
    src=pd.read_parquet(E/'scale_checks.parquet')
    a=src[src.key.isin(['SMH','NUSI'])].copy()
    f=a[a.key.eq('SMH')].copy()
    z=[]
    for stem in ['snapshots','single']:
        m=pd.read_csv(R/(stem+'.csv'))
        for row in m[m.status.eq('OK')].itertuples():
            data=(P/'web'/row.key).read_bytes()
            assert hashlib.sha256(data).hexdigest()==row.sha256
            q=json.loads(data)
            assert q['query_execution_status']=='Success' and len(q['rows'])<1000
            z.extend([dict(snapshot=row.key,**s) for s in q['rows']])
    v=pd.DataFrame(z)
    v.date=pd.to_datetime(v.date)
    for k in ['open','high','low','close','volume']:v[k]=v[k].astype(float)
    v.to_csv(P/'revisions.csv',index=False)
    b=v[v.act_symbol.eq('SMH')]
    rev=b[b.date.eq('2023-05-02')]
    assert len(rev)==3 and rev.volume.nunique()==1
    # Compare one full vintage on all six days, without cherry-picking the closest volume.
    m=b[b.snapshot.eq('SMH2023-05-09')][['date','close','volume']].rename(columns={'close':'snapshot_close','volume':'snapshot_volume'})
    a=a.merge(m,on='date',how='left')
    a['rev_err']=a.snapshot_close*a.snapshot_volume/(a.close*a.volume)-1
    a.to_csv(P/'two_actions.csv',index=False)
    assert a.rev_err.count()==6
    q=v[v.snapshot.str.startswith('solo_')]
    assert q.act_symbol.eq('QQQ').all()
    # Do not project one provider's volume to another provider's trading scope.
    x=pl.scan_parquet(D/'USA_research_D.parquet').filter(pl.col('ticker').is_in(['SMH','NUSI','QQQH'])).select(
        'ticker','date','adv21','open','close','volume','liquid_research').collect().to_pandas()
    cal=calendar(True)
    x['sid']=cal.get_indexer(x.date)
    sub=x[x.ticker.eq('SMH')&x.sid.between(cal.get_loc('2023-05-02'),cal.get_loc('2023-05-02')+20)].copy()
    change=rev.volume.iloc[0]-f.loc[f.date.eq('2023-05-02'),'volume_raw'].iloc[0]
    sub['alternative_adv']=sub.adv21-change*rev.close.iloc[0]/21
    sub.to_csv(P/'smh_adv.csv',index=False)
    detail={}
    for sym,start in [('SMH','2023-05-05'),('QQQH','2025-02-21')]:
        t=cal.get_loc(start)
        prior=x[x.ticker.eq(sym)&x.sid.between(t-1,t+251)&x.liquid_research]
        mem=pd.read_parquet(P/'USA_members.parquet',filters=[('asset','==',sym)])
        exposed=mem[mem.sid.isin(prior.sid)]
        detail[sym]=dict(old=int(len(prior)),retained=len(exposed),retained_dates=exposed.sid.nunique())
    return dict(pre=detail,smh_archived=int(rev.volume.iloc[0]),smh_difference=int(change),smh_max_error_new=float(a.rev_err.abs().max()),
        smh_max_error_old=float((f.value_ratio-1).abs().max()),smh_threshold_flips=int(((sub.adv21>=MIN)!=(sub.alternative_adv>=MIN)).sum()),
        smh_min_alternative=float(sub.alternative_adv.min()),smh_sessions=len(sub),qqqh_negative_queries=q.snapshot.nunique(),
        qqqh_verified_first_volume=False,automatic_promotions=0)
def exits():
    t=pd.read_csv(D/'USA_exit_priority.csv',keep_default_na=False,na_values=[''],parse_dates=['month'])
    e=pd.read_csv(E/'USA_899_E.csv',keep_default_na=False,na_values=[''],parse_dates=['reconciled_day_E'])
    t=t.merge(e[['SERIES_ID','reconciled_day_E','reconciled_E','consistent']],validate='1:1')
    s=pd.read_parquet(D/'USA_exit_history.parquet').sort_values(['SERIES_ID','date'])
    s['sid']=calendar(True).get_indexer(s.date)
    assert not s.duplicated(['SERIES_ID','date']).any() and s.sid.min()>=0
    s['flow']=s.close*s.volume
    g=s.groupby('SERIES_ID',sort=False)
    s['adv21']=g.flow.rolling(21,min_periods=21).mean().droplevel(0).where(g.sid.diff(20).eq(20))
    s['hist']=g.sid.diff(252).eq(252)
    s['pos']=(s.volume>0)&s.low.gt(0)&s.low.le(np.minimum(s.open,s.close))&s.high.ge(np.maximum(s.open,s.close))
    s['active253']=s['pos'].groupby(s.SERIES_ID).rolling(253,min_periods=253).sum().droplevel(0).eq(253)
    s=s.merge(t[['SERIES_ID','month','month_conflict','outside','review_identity','reconciled_day_E','SERIES_NAME']],on='SERIES_ID',validate='m:1')
    s=s[s.date.ge('2020-01-02')&s.date.lt(s.month)&~s.month_conflict&s.adv21.ge(MIN)&s['hist']].copy()
    assert s.SERIES_ID.nunique()==87
    assert (s.groupby('SERIES_ID').size().sort_index()==t[t.long_days>0].set_index('SERIES_ID').long_days.sort_index()).all()
    s['name_risk']=s.SERIES_NAME.str.contains(r'(?i)inverse|leverag|bear|bull|direxion daily|short|ultra|[23]x\b',na=True)
    s['candidate']=s.active253&~s.review_identity&~s.name_risk&(s.reconciled_day_E.isna()|s.date.le(s.reconciled_day_E))
    s['research_only']=True
    s.to_parquet(P/'exposure.parquet',index=False,compression='zstd')
    a=s[s.outside]
    u=a[a.candidate]
    u.groupby(['SERIES_ID','key']).agg(start=('date','min'),end=('date','max'),days=('date','size'),peak=('adv21','max'),terminal=('reconciled_day_E','first')).to_csv(P/'omitted.csv')
    dates=pd.read_csv(P/'USA_dates.csv').query("phase=='pre'")
    out={}
    for h,z in dates.groupby('H'):
        x=z.set_index('sid')
        for label,f in [('outside',a),('candidates',u)]:
            extra=f.groupby('sid').size().reindex(x.index,fill_value=0)
            out[str(h)+'_'+label]=dict(dates=len(x),affected=int(extra.gt(0).sum()),symbols=int(f[f.sid.isin(x.index)].SERIES_ID.nunique()),
                max_missing=int(extra.max()),sum_missing=int(extra.sum()),max_share=float((extra/(x.research+extra)).max()))
    return dict(ledger=len(t),bars=466270,long=87,outside=a.SERIES_ID.nunique(),screened=u.SERIES_ID.nunique(),day_pairs=len(u),
        screened_terminal=u[u.reconciled_day_E.notna()].SERIES_ID.nunique(),exposure=out)
def europe():
    sample=pd.read_parquet(E/'sample_2022.parquet')
    t=pd.read_csv(E/'XETRA_77.csv')
    q=pd.read_csv('xetra_checks.csv')
    u=q.merge(t[['isin','last_scheduled','last_sample','ticker','price_day','eur']],validate='1:1')
    u['day_candidate']=u.last_scheduled.fillna(u.last_sample)
    assert pd.to_datetime(u.day_candidate).dt.strftime('%d/%m').eq(u.day_month).all()
    u['certified']=False
    u.to_csv(P/'xetra_review.csv',index=False)
    r=sample[sample.key.eq('LU1923627092')].iloc[-1]
    ref=q.set_index('isin').loc[r.key]
    assert np.allclose(r[['open','high','low','close']].astype(float),ref[['open','high','low','close']].astype(float))
    return dict(issues=len(t),new_indications=len(q),terminal_confirmed=0,positive_reported=int(q.displayed_volume.gt(0).sum()),
        russia_matches_ohlc=True,russia_liquid_days=int(sample.adv21.ge(MIN).sum()),russia_last=float(r.close),
        russia_last_volume=int(r.volume),russia_last_adv=float(r.adv21),sample_full_history=int((sample.groupby('key').size()>=253).sum()))
if __name__=='__main__':
    green()
    out=dict(split=split(),survivorship=exits(),europe=europe())
    (R/'diagnostics.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)
