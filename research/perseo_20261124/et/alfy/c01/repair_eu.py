"""Retrospective quote reconstruction. No future comparisons, no imputed OHLC."""
from ingest import *
from prior_reference import with_delta
from src.features import roll
from src.universe import winners
from src.data import C
import pyarrow as pa,pyarrow.parquet as pq
F=['open','high','low','close','volume']
def build(x,dates,keys,cols):
    i=dates.get_indexer(x.date)
    j=keys.get_indexer(x.key)
    keep=(i>=0)&(j>=0)
    assert not x.loc[keep].duplicated(['key','date']).any()
    for col in cols:
        a=np.full((len(dates),len(keys)),np.nan)
        a[i[keep],j[keep]]=x[col].to_numpy(dtype=float)[keep]
        yield a
def good(arr):
    o,h,l,c,v=arr
    return (np.isfinite(o)&np.isfinite(h)&np.isfinite(l)&np.isfinite(c)&np.isfinite(v)&
      (l>0)&(l<=np.minimum(o,c))&(h>=np.maximum(o,c))&(v>=0)&(v==np.floor(v)))
def lag(a):
    prev=np.full(a.shape,np.nan)
    prev[1:]=a[:-1]
    return prev
def context(a,window=42):
    return pd.DataFrame(a).rolling(window,min_periods=1).sum().to_numpy()
def ticker_evidence(keys,dates,m):
    b=pd.read_parquet(P/'db.parquet')
    b=b[(b.currency=='EUR')&~b.conflict&b.key.isin(keys)].copy()
    b['ok']=(b.ticker+'.DE')==b.key.map(m.set_index('key').symbol)
    b['month']=pd.PeriodIndex(b.month,freq='M')
    table=b.pivot(index='month',columns='key',values='ok').reindex(columns=keys)
    # A full month of lag, only as a historical cross-check (publication time unavailable).
    return table.reindex(dates.to_period('M')-2).eq(True).to_numpy()

def repair(arr,ft,third,intr,ref,listed,venue):
    o,h,l,c,v,adj,sp,div=arr
    orig=arr[:5]
    ok=good(orig)
    raw=ok&(v>0)
    ftvalid=good(ft)&(ft[4]>0)
    thirdvalid=good(third)&(third[4]>0)
    binvalid=good(intr)&(intr[4]>0)
    # FT has a venue and a ticker but not always an ISIN. Require a live match with prior bars.
    with np.errstate(divide='ignore',invalid='ignore'):
        paired=raw&ftvalid
        aligned=paired&(np.abs(c/ft[3]-1)<.0015)&(np.abs(v/ft[4]-1)<.05)
        agreement=ftvalid&thirdvalid&(np.abs(ft[3]/third[3]-1)<.0015)&(ft[4]==third[4])
        notional=ftvalid&thirdvalid&(np.abs((ft[3]*ft[4])/(third[3]*third[4])-1)<.0015)
        okbin=ftvalid&binvalid&(np.abs(ft[3]/intr[3]-1)<.0015)&(ft[4]==intr[4])
        accepted=(context(lag(aligned.astype(float)))>=5)&(
            context(lag(aligned.astype(float)))>=.75*context(lag(paired.astype(float))))
        prev=pd.DataFrame(np.where(raw,c,np.nan)).shift(1).ffill(limit=7).to_numpy()
        closeby=np.abs(ft[3]/prev-1)<.22
    # Carrying the reference within seven sessions is only an outlier guard. It never writes a price.
    need=~raw&listed
    code=np.zeros(c.shape,dtype=np.int8)
    code[need&ftvalid&accepted&closeby&ref&~thirdvalid&~binvalid]=1
    # Retain FT in the scale validated against prior primary quotes only.
    code[need&ftvalid&accepted&closeby&ref&notional&~binvalid]=6
    code[need&okbin]=2
    code[need&binvalid&~ftvalid]=3
    # Possible vendor dividend adjustments. Never use ARIVA as a standalone raw quote.
    code[need&agreement]=5
    # Allow an independent re-establishment of earlier FT quotes from dated venue records.
    # Require trailing daily evidence, lagged ISIN + ticker + currency and a recent FIRDS status.
    previous_ft=pd.DataFrame(np.where(ftvalid,ft[3],np.nan)).shift().ffill(limit=7).to_numpy()
    with np.errstate(divide='ignore',invalid='ignore'):
        own=abs(ft[3]/previous_ft-1)<.22
    known=(context(lag(ftvalid.astype(float)),21)>=5)&own
    scale=(context(lag(paired.astype(float)))<1)|accepted
    extend=need&(code==0)&~(c>0)&ftvalid&~binvalid&~thirdvalid&ref&venue&known&scale
    code[extend]=7
    new=[]
    for i,r in enumerate(orig):
        new.append(np.select([code==3,code>0],[intr[i],ft[i]],default=r))
    # Do not silently attach a made-up distribution or adjusted price to missing evidence.
    return new,code,dict(value_ari=notional,agree_ft_ari=agreement,both_ft_ari=ftvalid&thirdvalid,
      agree_ft_bins=okbin,both_ft_bins=ftvalid&binvalid,ft_guard_reject=need&ftvalid&(code==0),
      has_new_no_action_info=(code>0)&(~np.isfinite(div)|~np.isfinite(sp)))
def measure(new,arr,code,ref,relax=False):
    c=new[3];v=new[4];adj,sp,div=arr[5:]
    valid=good(new)
    trad=valid&(v>0)
    adv=roll(np.where(valid,c*v,np.nan),21)
    a=trad&(adv>=C['adv_min'])
    with np.errstate(divide='ignore',invalid='ignore'):
        r=(c+div)/lag(c)-1
        check=adj/lag(adj)-1
        edge=(code>0)|(lag(code)>0)
        usable=(valid if relax else trad)
        consecutive=usable&(lag(usable)==1)&(sp==1)&(div>=0)
        matches=(np.abs(check-r)<=.0075)|edge
        r=np.where(consecutive&matches&np.isfinite(r)&(abs(r)<.25),r,np.nan)
    ready=a&np.isfinite(roll(r,252))&(roll(r,21,'std')>0)&ref
    return adv,a,r,ready
def summaries(t,lin,ref,d,names,group):
    use=d>=DAY
    ix=names.isin(group)
    label=group.name
    flags={k:a[:,ix] for k,a in t.items()}
    daily=pd.DataFrame({k:a[use].sum(1) for k,a in flags.items()},index=d[use])
    ret,adv=lin[0][:,ix],lin[1][:,ix]
    z=np.zeros_like(flags['check'])
    selected=names[ix].to_numpy()
    for i in np.flatnonzero(use&flags['check'].any(1)):
        z[i,winners(ret[i-62:i+1],adv[i],flags['check'][i],selected)[0]]=True
    daily['after_clones']=z[use].sum(1)
    daily.index.name='date'
    prev=pd.read_csv('../b01/results/'+label+'_daily.csv',parse_dates=['date']).set_index('date')
    daily['prior_check']=prev.check
    daily['prior_after_clones']=prev.after_clones
    daily['prior_liquid']=prev.liquid
    daily.to_csv(R/(label+'_days.csv'))
    by=daily.groupby(daily.index.year).median()
    by.to_csv(R/(label+'_years.csv'))
    recap={k:int(daily[k].sum()) for k in ['extended_gap','monthly_code','notional_code','filled','was_zero','was_bad','was_absent','before_valid','after_valid','ft_guard_reject','verified_2','has_new_no_action_info','internal_gap','gap_remaining','bad_remaining','zeros_left']}
    for k in ['liquid','prior_liquid','check','strict_before','prior_check','relaxed','after_clones','prior_after_clones']:
        recap[k+'_median']=float(daily[k].median())
        recap[k+'_empty']=int(daily[k].eq(0).sum())
    recap['series_repaired']=int(flags['filled'][use].any(0).sum())
    return recap
def run():
    require()
    assert C['adv_min']==1e6
    m=pd.read_parquet(B/'chart_meta.parquet')
    universe=pd.read_parquet(B/'EU_series.parquet').index.rename('EU')
    tr=pd.read_parquet(B/'TR_series.parquet').index.rename('TR')
    m=m[(m.src=='OLC')&m.key.isin(universe)]
    d=sessions('XETR')
    y=pd.read_parquet(B/'chart_prices.parquet').merge(m[['rid','key','snapshot_listing']],on='rid',validate='m:1')
    y=y[y.date>=pd.to_datetime(y.snapshot_listing)]
    ft=pd.read_parquet(P/'ft.parquet');ft.date=pd.to_datetime(ft.date)
    ar=pd.read_parquet(P/'ariva.parquet')
    bins=pd.read_parquet(P/'bins.parquet')
    bins.date=pd.to_datetime(bins.date)
    bins=bins.merge(m[['key','symbol']],on=['key','symbol'],validate='m:1')
    e=pd.read_parquet(B/'xeta.parquet')
    pieces=[]
    writer=None
    for start in range(0,len(universe),260):
        keys=universe[start:start+260]
        arrays=[list(build(x[x.key.isin(keys)],d,keys,cols)) for x,cols in [(y,F+['adj','split','dist']),(ft,F),(ar,F),(bins,F)]]
        raw=arrays[0]
        updates=pd.read_parquet(P/'deltas.parquet')
        ref=with_delta(d,keys,e,updates)
        for last in ['2020-07-22','2021-01-05','2022-05-10','2025-01-30']:
            day=pd.Timestamp(last)
            use=d<=day
            test=with_delta(d[use],keys,e[e.snapshot<day],updates[updates.publication<day])
            np.testing.assert_array_equal(test,ref[use])
        listed=(d.to_numpy()[:,None]>=pd.to_datetime(m.set_index('key').snapshot_listing.reindex(keys)).to_numpy()[None,:])
        venue=ticker_evidence(keys,d,m)
        args=[*arrays,ref,listed,venue]
        new,code,diag=repair(*args)
        # Exact prefix invariance of all edits and rolling classifications in every block.
        adv,liquid,ret,check=measure(new,raw,code,ref)
        for end in ('2023-12-05','2025-10-24','2026-03-06'):
            j=d.searchsorted(end,side='right')
            clip=[[a[:j] for a in b] for b in arrays]
            nn,cc,_=repair(*clip,ref[:j],listed[:j],venue[:j])
            np.testing.assert_array_equal(cc,code[:j])
            for newval,b in zip(measure(nn,clip[0],cc,ref[:j]),[adv,liquid,ret,check]):
                np.testing.assert_array_equal(newval,b[:j])
        strict_before=measure(raw[:5],raw,np.zeros_like(code),ref)[3]
        relaxed=measure(new,raw,code,ref,True)[3]
        present=raw[3]>0
        # A two-sided count for descriptive coverage only. Never used in filtering.
        gap=~present&np.maximum.accumulate(present,axis=0)&np.maximum.accumulate(present[::-1],axis=0)[::-1]
        filled=code>0
        was_zero=filled&good(raw[:5])&(raw[4]==0)
        was_absent=filled&~present
        was_bad=filled&~(was_zero|was_absent)
        expanded=new[3]>0
        expanded_gap=~expanded&np.maximum.accumulate(expanded,axis=0)&np.maximum.accumulate(expanded[::-1],axis=0)[::-1]
        diag.update(extended_gap=expanded_gap,monthly_code=code==7,notional_code=code==6,filled=filled,was_zero=was_zero,was_bad=was_bad,was_absent=was_absent,verified_2=(code==2)|(code==5),
             internal_gap=gap,gap_remaining=gap&~filled,zeros_left=good(new)&(new[4]==0),bad_remaining=present&~good(new),
             before_valid=good(raw[:5])&(raw[4]>0),after_valid=good(new)&(new[4]>0),
             liquid=liquid,check=check,relaxed=relaxed,strict_before=strict_before)
        assert np.array_equal(diag['before_valid']|filled,diag['after_valid'])
        i,j=np.where(present|filled|np.isfinite(raw[4]))
        frame=dict(date=d[i],isin=keys[j],source_code=code[i,j],tr=keys[j].isin(tr))
        for field,row,v in zip(F,raw,new):
            frame[field]=v[i,j]
            frame['orig_'+field]=np.where(filled[i,j],row[i,j],np.nan)
        for field,v in zip(['adj_original','split','dist','ret_research','adv21','ready'],[*raw[5:],ret,adv,check]):frame[field]=v[i,j]
        table=pa.Table.from_pandas(pd.DataFrame(frame),preserve_index=False)
        if writer is None:writer=pq.ParquetWriter(P/'XETRA.parquet',table.schema,compression='zstd')
        writer.write_table(table)
        pieces.append((diag,ret,adv,new[4],code))
        print(start,filled.sum(),flush=True)
    writer.close()
    diag={k:np.column_stack([p[0][k] for p in pieces]) for k in pieces[0][0]}
    lin=[np.column_stack([p[i] for p in pieces]) for i in range(1,5)]
    report={}
    for group in [tr,universe]:
        report[group.name]=summaries(diag,lin,None,d,universe,group)
    q=pd.read_parquet(B/'TR_948.parquet')
    i=d.get_indexer(q.signal);j=universe.get_indexer(q['isin'])
    ok=(j>=0)&q['isin'].isin(tr).to_numpy()
    q['adv21_rebuilt']=np.where(ok,lin[1][i,j],np.nan)
    q['adv_volume_pass']=ok&diag['liquid'][i,j]
    q['valid_history']=ok&diag['check'][i,j]
    q['source_code']=np.where(ok,lin[3][i,j],-1)
    q['was_repaired_21']=ok&(roll(diag['filled'].astype(float),21,'sum')[i,j]>0)
    q.to_parquet(P/'alerts.parquet',index=False)
    q.groupby('category_with_zero').agg(cases=('signal','size'),changed_21=('was_repaired_21','sum'),
      now_liquid=('adv_volume_pass','sum'),ready=('valid_history','sum')).to_csv(R/'alerts.csv')
    (R/'EU_TR.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report)
if __name__=='__main__':run()
