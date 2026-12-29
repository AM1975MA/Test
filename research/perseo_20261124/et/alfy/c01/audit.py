from ingest import *
from us_direct import direct
import pyarrow.parquet as pq,pyarrow as pa
from repair_eu import F
def check_rows():
    u=pd.read_csv(W/'symfile')
    s=pd.read_parquet(B/'sec_reports.parquet')
    sec=s[s.FUND_TICKER_SYMBOL.ne('')].groupby('FUND_TICKER_SYMBOL').SERIES_ID.nunique()
    # Retrospective exclusions and risk flags, not a contemporaneous universe.
    bad=r'(?i)\b(?:[0-9]+(?:\.\d+)?x|leverag\w*|inverse|ultra(?:pro|short)?\w*|short|bear|bull|direxion daily)\b'
    risk=u.security_name.str.contains(bad,regex=True,na=False)
    ok=set(u.loc[u.is_etf.eq(1)&u.is_test_issue.eq(0)&~risk,'act_symbol'])&set(sec[sec.eq(1)].index)
    blocked=set(s.loc[s.IS_MULTI_INVERSE_INDEX.eq('Y'),'FUND_TICKER_SYMBOL'])
    ok-=blocked
    assert not {'ESGL','GRAG','HAO','TQQQ','SQQQ'}&ok
    pd.DataFrame({'ticker':sorted(ok)}).to_parquet(P/'US_reference_filter.parquet')
    f=pq.ParquetFile(P/'USA.parquet')
    counts=[]
    writer=None
    for b in f.iter_batches(batch_size=200000):
        r=b.to_pandas()
        if 'index' in r.columns:r=r.drop(columns='index')
        valid=r.open.gt(0)&r.volume.gt(0)&r.high.ge(np.maximum(r.close,r.open))&r.low.le(np.minimum(r.close,r.open))&r.low.gt(0)
        clean=r.ticker.isin(ok)&r.matching_etf&valid&~r.cash_conflict&~r.source_code.eq(4)
        r['screen_research']=clean
        r['liquid_research']=clean&r.adv21.ge(1e6)
        ids=r.date.ge(DAY)
        counts.append(pd.DataFrame(dict(clean=clean,liquid_research=r.liquid_research,
            repaired=clean&r.source_code.gt(0),repaired_ineligible=~clean&r.source_code.gt(0))).loc[ids].groupby(r.date[ids]).sum())
        tb=pa.Table.from_pandas(r,preserve_index=False)
        if writer is None:writer=pq.ParquetWriter(P/'USA_research.parquet',tb.schema,compression='zstd')
        writer.write_table(tb)
    writer.close()
    stats=pd.concat(counts).groupby(level=0).sum()
    stats.to_csv(R/'US_filtered.csv')
    return dict(liquid_after_reference=float(stats.liquid_research.median()),recovered_screened=int(stats.repaired.sum()),
                recovered_not_screened=int(stats.repaired_ineligible.sum()))
def coverage():
    report={}
    for part in ('USA','XETRA'):
        cols=['date','ticker' if part=='USA' else 'isin','close','orig_close','source_code']
        x=pd.read_parquet(P/(part+'.parquet'),columns=cols)
        x=x[x.date.ge(DAY)]
        labels=cols[1]
        dates=sessions('XNYS' if part=='USA' else 'XETR')
        dates=dates[dates>=DAY]
        matrix=x.pivot(index='date',columns=labels,values='close').reindex(dates)
        x['old']=x.close.where(x.source_code.eq(0),x.orig_close)
        old=x.pivot(index='date',columns=labels,values='old').reindex(dates)
        def gaps(m):
            valid=m.gt(0)
            return ~valid&valid.cummax()&valid.iloc[::-1].cummax().iloc[::-1]
        internal=gaps(old)
        remaining=internal&~matrix.gt(0)
        ext=gaps(matrix)
        unresolved=[]
        for label,field in [('previous',remaining),('extended',ext&~internal)]:
            i,j=np.where(field)
            unresolved.append(pd.DataFrame(dict(date=dates[i],key=field.columns[j],scope=label)))
        pd.concat(unresolved).to_parquet(P/(part+'_gaps.parquet'),index=False)
        for subset in (['TR','EU'] if part=='XETRA' else ['USA']):
            keys=pd.read_parquet(B/(subset+'_series.parquet')).index
            report[subset]=dict(windows=int(internal[keys].sum().sum()),missing=int(remaining[keys].sum().sum()),
                  new_span_gaps=int(ext[keys].sum().sum()))
            in_group=x[labels].isin(keys)
            codes=x[in_group].groupby('source_code').size()
            report[subset]['source_codes']={str(k):int(v) for k,v in codes.items() if k!=0}
        if part=='USA':
            c=direct()
            hits=x.merge(c,how='inner',left_on=['ticker','date'],right_on=['key','date'],suffixes=('_selected','_live'))
            same=hits[hits.source_code.ge(4)]
            np.testing.assert_array_equal(same.close_selected,same.close_live)
            info=report['USA']
            info['live_rows']=len(c)
            info['live_edits']=len(same)
            info['sep22_old_gaps']=int(internal.loc['2026-09-22'].sum())
            info['sep22_remaining']=int(remaining.loc['2026-09-22'].sum())
        del x,matrix,old,internal,remaining,ext
    return report
def verify_eu():
    q=pd.read_parquet(P/'alerts.parquet')
    bars=pd.read_parquet(P/'XETRA.parquet',columns=['date','isin','close','volume','tr','adv21'])
    bars=bars[bars.tr&bars['isin'].isin(q['isin'])]
    x=q.merge(bars,left_on=['signal','isin'],right_on=['date','isin'],how='left')
    ok=x.adv21_rebuilt.notna()
    np.testing.assert_allclose(x.adv21_rebuilt[ok],x.adv21[ok],rtol=1e-10)
    dates=sessions('XETR')
    f=bars.pivot(index='date',columns='isin',values='close').reindex(dates)
    v=bars.pivot(index='date',columns='isin',values='volume').reindex(dates)
    i=dates.get_indexer(x.signal[ok])
    j=f.columns.get_indexer(x.loc[ok,'isin'])
    got=(f*v).to_numpy()[i[:,None]-np.arange(21),j[:,None]].mean(1)
    np.testing.assert_allclose(got,x.adv21_rebuilt[ok],rtol=1e-8)
    db=pd.read_parquet(P/'db_identifiers.parquet')
    ge=pd.read_parquet(B/'xeta.parquet')
    dead=ge[ge.termination.between(DAY,END)].groupby('isin').termination.min()
    minute=pd.read_parquet(P/'bins.parquet')
    minute.date=pd.to_datetime(minute.date)
    closed=minute[minute.key.isin(dead.index)].copy()
    closed['termination']=closed.key.map(dead)
    closed['prior']=closed.date<closed.termination
    closed.to_parquet(P/'XETA_exits.parquet',index=False)
    ar=pd.read_parquet(P/'ariva.parquet')
    import gzip
    log=pd.read_csv(P/'ariva_log.csv')
    for row in log[log.bars.gt(0)].itertuples():
        path=P/'ariva'/(row.key+'_'+row.month+'.gz')
        assert hashlib.sha256(gzip.decompress(path.read_bytes())).hexdigest()==row.sha256
    return dict(checked_means=int(ok.sum()),original_flags=len(q),
          now_pass=int(q.adv_volume_pass.sum()),before=int(q.category_with_zero.eq('still_above').sum()),
          validated_history=int(q.valid_history.sum()),ariva_funds=ar.key.nunique(),ariva_bars=len(ar),
          ariva_months=int(log.bars.gt(0).sum()),ariva_venue_rejections=int(log.status.eq('venue').sum()),
          intraday_before_termination=closed[closed.prior].key.nunique(),
          intraday_after_or_at_termination=closed[~closed.prior].key.nunique())
if __name__=='__main__':
    require()
    x=coverage()
    x['USA'].update(check_rows())
    x['verification']=verify_eu()
    for market in ['TR','EU','USA']:
        v=json.loads((R/('USA.json' if market=='USA' else 'EU_TR.json')).read_text())
        if market!='USA':v=v[market]
        assert sum(x[market]['source_codes'].values())==v.get('filled',v.get('recovered'))
        assert x[market]['missing']==v.get('inside_left',v.get('gap_remaining'))
    (R/'audit.json').write_text(json.dumps(x,indent=2)+'\n')
    print(x)
