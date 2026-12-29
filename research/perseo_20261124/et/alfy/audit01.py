"""Read-only forensic checks. Aggregates public, listing-level output private.
Use python audit01.py /directory/containing/the/seven/input/archives.
"""
import os
for key in ['OMP_NUM_THREADS','MKL_NUM_THREADS','OPENBLAS_NUM_THREADS']:
    os.environ[key]='1'
import hashlib,sys,io,json,zipfile,functools
from pathlib import Path
import numpy as np
import pandas as pd
import exchange_calendars as ec
from src.gates import require
from src.data import ROOT,C
from src.features import roll
R=ROOT/'results'
PRIV=ROOT/'private'
START='2020-01-01'
END='2026-11-02'
fields=['open','high','low','close','volume']

def load_archives(base):
    require()
    z={}
    for line in (ROOT/'inputs.sha256').read_text().splitlines():
        sha,name=line.split('  ')
        paths=list(base.rglob(name))
        if len(paths)!=1: raise ValueError(name)
        with paths[0].open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=sha: raise ValueError(name)
        z[name]=zipfile.ZipFile(paths[0])
    return [next(v for k,v in z.items() if k.startswith(s)) for s in
            ['Perseo_EQ17','Perseo_F29','Perseo_W17','Perseo_W18','OLC108','149etf','ETF_EU155']]

def readnp(z,k):
    with np.load(io.BytesIO(z.read(k)),allow_pickle=False) as d:
        return {key:d[key] for key in d.files}

def geom(o,h,l,c,v):
    price=(np.isfinite(o)&np.isfinite(h)&np.isfinite(l)&np.isfinite(c)&
           (o>0)&(l>0)&(c>0)&(h>0))
    good=price&(l<=np.minimum(o,c))&(h>=np.maximum(o,c))
    return price,good,good&np.isfinite(v)&(v>0)&(v==np.floor(v))

@functools.lru_cache(None)
def calendar(m):
    return ec.get_calendar(m).sessions_in_range(START,END)

def join_date(d):
    return '|'.join(d.strftime('%Y-%m-%d'))

def summarize(x):
    return {k:int(v.sum()) for k,v in x.items()}

def main_group(m,w,eq,orig,rep,conf):
    q=readnp(eq,f'pannelli/{m}.npz')
    f=readnp(orig,f'Perseo_F29/frozen/corrette/{m}.npz')
    names=pd.Index(q['names'])
    dates=pd.DatetimeIndex(q['dates'])
    assert dates.is_unique and dates.is_monotonic_increasing and names.is_unique
    assert np.array_equal(f['names'],names) and np.array_equal(f['dates'][:len(dates)],dates)
    assert w.ticker.is_unique and set(w.ticker)==set(names)
    w=w.set_index('ticker').loc[names]
    use=(dates>=START)&(dates<=END)
    dt=dates[use]
    base='XNYS' if m=='USA' else 'XETR'
    sess=calendar(base)
    a={k:q[k][use] for k in fields}
    o,h,l,c,v=[a[k] for k in fields]
    price,geo,ok=geom(o,h,l,c,v)
    changes=np.zeros_like(ok)
    for k in fields:
        changes|=~np.isclose(f[k][:len(dates)][use],a[k],equal_nan=True,rtol=0,atol=0)
    good_close=np.isfinite(c)&(c>0)
    gap=(~good_close)&np.maximum.accumulate(good_close,axis=0)&np.maximum.accumulate(good_close[::-1],axis=0)[::-1]
    rb=rep[(rep.area==m)&rep.data.between(START,END)&(rep.dopo>rep.data)]
    cc=conf[(conf.area==m)&conf.data.between(START,END)&(conf.tipo=='da verificare')]
    assert not rb.duplicated(['data','codice']).any()
    i,j=dt.get_indexer(rb.data),names.get_indexer(rb.codice)
    assert (i>=0).all() and (j>=0).all()
    # Earliest possible time of verification from the documented right-hand anchor.
    # This is only a lower bound, not a reconstruction of actual release times.
    right=np.full(c.shape,-1,dtype=np.int32)
    right[i,j]=dt.searchsorted(rb.dopo)
    row=np.arange(len(dt))[:,None]
    waiting=right>row
    risk=np.zeros_like(ok)
    for off in range(0,len(names),200):
        sl=slice(off,off+200)
        risk[:,sl]=pd.DataFrame(right[:,sl]).rolling(253,min_periods=1).max().to_numpy()>row
    # Compare ratios across nearby bars; do not reinterpret a delayed factor as a fill.
    closejump=np.zeros_like(ok)
    with np.errstate(divide='ignore',invalid='ignore'):
        closejump[1:]=(np.abs(c[1:]/c[:-1]-1)>.25)&good_close[1:]&good_close[:-1]
    mask={'close':good_close,'open_absent_with_close':good_close&~(np.isfinite(o)&(o>0)),
          'internal_absent_close':gap,'invalid_envelope':price&~geo,
          'volume_missing_or_zero':good_close&~(np.isfinite(v)&(v>0)),
          'zero_range':geo&(l==h),'ohlcv_positive':ok,'jump25':closejump,
          'changed_vs_F29':changes,'later_anchor':waiting,'rolling253_exposure':risk}
    totals=summarize(mask)
    assert totals['later_anchor']==len(rb)
    result=dict(universe=m,first=str(dt.min().date()),last=str(dt.max().date()),sessions=len(dt),
        instruments=len(names),cells=int(c.size),missing_isin=int(w['isin'].isna().sum()),
        ref_calendar=base,only_panel=join_date(dt.difference(sess)),only_calendar=join_date(sess.difference(dt)),
        later_anchor_ids=rb.codice.nunique(),later_anchor_sessions=rb.data.nunique(),
        max_anchor_days=int((rb.dopo-rb.data).dt.days.max()) if len(rb) else 0,
        unresolved_source_rows=len(cc),**totals)
    detail=pd.DataFrame({k:val.sum(0) for k,val in mask.items()},index=names)
    detail['universe']=m
    detail.index.name='listing'
    detail.reset_index().to_parquet(PRIV/f'{m}_qualita.parquet',index=False)
    bydate=pd.DataFrame({k:val.sum(1) for k,val in mask.items()},index=dt)
    bydate.index.name='date'
    bydate['universe']=m
    bydate.reset_index().to_csv(R/f'01_{m}_giorni.csv',index=False)
    ty=bydate.drop(columns='universe').groupby(dt.year).sum()
    ty['universe']=m
    ty.index.name='year'
    extra={}
    if m=='TR':
        ax=readnp(eq,'conto_TR/assi.npz')
        assert np.array_equal(names,ax['names']) and np.array_equal(dt,ax['dates'])
        raw=readnp(eq,'conto_TR/barre.npz')['raw']
        oo,ll,hh,cl,vol,div,sp,observed=np.moveaxis(raw,2,0)
        _,g,tr=geom(oo,hh,ll,cl,vol)
        nominal=tr&(observed==1)
        event=np.isfinite(div)&np.isfinite(sp)&(sp>0)&(div>=0)
        nominal_actions=nominal&event
        valid=nominal_actions&~waiting
        inferred=oo*c/cl
        comparable=nominal&np.isfinite(inferred)&(inferred>0)&np.isfinite(o)&(o>0)
        extra=dict(nominal_positive=int(nominal.sum()),positive_without_events=int((nominal&~event).sum()),
            nonzero_div=int((div>0).sum()),nontrivial_split=int((np.isfinite(sp)&(sp!=1)).sum()),
            nominal_with_later_anchor=int((nominal&waiting).sum()),comparisons=int(comparable.sum()),
            open_diff_gt_1bp=int((comparable&(np.abs(o/inferred-1)>.0001)).sum()),
            open_diff_gt_1pct=int((comparable&(np.abs(o/inferred-1)>.01)).sum()))
        v1=roll(np.where(nominal_actions,cl*vol,np.nan),21)>=C['adv_min']
        v2=roll(np.where(valid,cl*vol,np.nan),21)>=C['adv_min']
        # Strict counterfactual excludes any retroactive repair even once anchored.
        ready=v2&(roll(valid.astype(float),253,'sum')==253)
        rows=pd.DataFrame(dict(date=dt,unrestricted=v1.sum(1),no_repairs=v2.sum(1),
                no_repairs_253=ready.sum(1),susceptible=(risk&v1).sum(1)))
        rows.to_csv(R/'01_TR_liquidita.csv',index=False)
        extra.update(adv21_median=int(np.median(v1[20:].sum(1))),
            adv21_median_clean=int(np.median(v2[20:].sum(1))),
            adv_affected_cells=int((v1&~v2).sum()),adv_affected_days=int((v1&~v2).any(1).sum()),
            adv21_end=int(v1[-1].sum()),ready_last=int(ready[-1].sum()),
            ready_last_year_median=int(np.median(ready[dt.year==2026].sum(1))))
    return result,ty.reset_index(),extra

def source_series(frame,market,cohort,symbol,ex):
    frame=frame.rename(columns=str.lower)
    idx=pd.to_datetime(frame.date,errors='raise')
    keep=idx.between(START,END)
    a=frame.loc[keep,fields].astype(float)
    a.index=pd.DatetimeIndex(idx[keep])
    dupe=a.index.duplicated(keep=False)
    cal=calendar(ex)
    price,geo,ok=geom(*a.values.T)
    return dict(universe=market,source=cohort,symbol=symbol,bars=len(a),
       duplicates=int(dupe.sum()),invalid=int((~geo).sum()),valid_positive=int(ok.sum()),
       volume_zero=int((a.volume==0).sum()),off_calendar=int((~a.index.isin(cal)).sum()))

def extended(eq,usa,eu,olc,new,w):
    out=[]
    eu0=zipfile.ZipFile(io.BytesIO(eu.read('SOURCE_DATA/eu148_final_corrected_ohlcv.zip')))
    for z,market,cohort in [(usa,'USA','149'),(eu0,'EU','EU148')]:
        for f in z.namelist():
            if not f.endswith('.csv') or f=='raw_ticker_csv/universe.csv' or (market=='USA' and f in ['coverage.csv','universe.csv']): continue
            if market=='EU' and not f.startswith('raw_ticker_csv/'):continue
            a=pd.read_csv(z.open(f))
            out.append(source_series(a,market,cohort,Path(f).stem,'XNYS' if market=='USA' else 'XETR'))
    catalog=pd.read_csv(olc.open('OLC108/data/UNIVERSE_COVERAGE.csv'))
    chosen=catalog[(catalog.instrument_type=='ETF')&catalog.admitted]
    assert chosen.symbol.is_unique and chosen['isin'].is_unique
    assert (chosen.provider_currency=='EUR').all()
    for sym in chosen.symbol:
        a=pd.read_csv(olc.open('OLC108/data/prices/'+sym+'.csv.gz'),compression='gzip')
        q=source_series(a,'EU','OLC108',sym,'XETR')
        out.append(q)
    # Secondary snapshots for USA and EU. No claim that these are unrevised quotes.
    for market in ('USA','EU'):
        for sym in w.loc[w.market==market,'symbol']:
            key='cache/yahoo/'+sym+'.csv.gz'
            if key not in eq.NameToInfo: continue
            a=pd.read_csv(eq.open(key),compression='gzip')
            out.append(source_series(a,market,'EQ17_cache',sym,'XNYS' if market=='USA' else 'XETR'))
    reg=pd.read_csv(new.open('W18/privato/anagrafica.csv'))
    for b in reg[reg.ammesso].itertuples():
        data=new.read('W18/privato/raw/'+b.ticker+'.json')
        assert hashlib.sha256(data).hexdigest()==b.sha256
        d=json.loads(data)['chart']['result'][0]
        meta=d['meta']
        assert meta['instrumentType']=='ETF' and meta['symbol']==b.ticker and meta['currency']==C['currency'][b.area]
        a=pd.DataFrame(d['indicators']['quote'][0])
        a['date']=pd.to_datetime(d['timestamp'],unit='s',utc=True).tz_convert(meta['exchangeTimezoneName']).tz_localize(None).normalize()
        out.append(source_series(a,b.area,'W18',b.ticker,'XNYS' if b.area=='USA' else 'XETR'))
    src=pd.DataFrame(out)
    src.to_parquet(PRIV/'fonti.parquet',index=False)
    stats=src.groupby(['universe','source']).sum(numeric_only=True)
    stats.insert(0,'n',src.groupby(['universe','source']).size())
    stats.to_csv(R/'01_archivi.csv')
    return dict(xetra_today_etf=int((catalog.instrument_type=='ETF').sum()),
        xetra_snapshot_rows=len(chosen),retrieved=str(chosen.retrieved_utc.min())[:10],
        before_listing=int(chosen.quotes_before_current_listing.sum()),
        quarantined=int(chosen.quarantined_bar_count.sum()))

def audit(base):
    (R/'gate01.json').unlink(missing_ok=True)
    eq,orig,cat,new,olc,usa,eu=load_archives(base)
    PRIV.mkdir(exist_ok=True)
    w=pd.read_csv(cat.open('W17/privato/universo.csv'))
    rep=pd.read_csv(eq.open('controlli/rettifiche.csv'),parse_dates=['data','dopo'])
    conf=pd.read_csv(eq.open('controlli/conflitti.csv'),parse_dates=['data'])
    results=[];years=[]
    ext={}
    for m in ['TR','USA','EU']:
        out,ty,more=main_group(m,w[w.market==m],eq,orig,rep,conf)
        print(out,more,flush=True)
        results.append(out)
        years.append(ty)
        ext.update(more)
    pd.DataFrame(results).to_csv(R/'01_audit.csv',index=False)
    pd.concat(years).to_csv(R/'01_anni.csv',index=False)
    lag=rep[rep.data.between(START,END)&(rep.dopo>rep.data)].copy()
    lag['days']=(lag.dopo-lag.data).dt.days
    lag[['area','codice','isin','data','dopo','days','tipo']].to_parquet(PRIV/'ancore.parquet',index=False)
    ext.update(anchor_rows=len(lag),anchor_unique=len(lag.drop_duplicates(['isin','data'])),
       median_lag_days=float(lag.days.median()),tr_eu_isins=len(set(w[w.market=='TR']['isin'])&set(w[w.market=='EU']['isin'])))
    ext.update(extended(eq,usa,eu,olc,new,w))
    (R/'01_dettagli.json').write_text(json.dumps(ext,indent=2)+'\n')
    print(ext)
    print('Run verify01.py to reconcile inputs and decide the quality gate.')

if __name__=='__main__':
    if not __debug__: raise RuntimeError('assertions required')
    audit(Path(sys.argv[1]))
