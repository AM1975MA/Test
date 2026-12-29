"""Quarantine lanes: test data quality without training or using inferred publishing dates."""
import numpy as np
import pandas as pd
import json,re,zipfile,subprocess
from pathlib import Path
from raw import P,root,archive,sessions,DAY,END,FIELDS
from src.gates import require
from src.data import C
from src.universe import winners
from src.features import roll
from src.costs import costs

def tr_snapshot():
    out=[]
    with archive('Perseo_W18') as w:
        (root/'tr18').write_bytes(w.read('W18/privato/listino.pdf'))
    for tag in ('tr18','tr'):
        text=subprocess.check_output(['pdftotext','-layout',str(root/tag),'-'],stderr=subprocess.DEVNULL).decode()
        part=text.split('\nETF\n',1)[1]
        ids=set(re.findall(r'(?m)^\s*([A-Z]{2}[A-Z0-9]{9}\d)\s+',part))
        assert len(ids)>1800
        out.append(ids)
    return out

def asof_eu(dates,ids,observations):
    # No backfill before first publication. A stale snapshot is not carried beyond 7 days.
    a=observations.pivot_table(index='snapshot',columns='isin',values='observed_active',aggfunc='max')
    a=a.reindex(columns=ids).eq(True)
    pos=a.index.searchsorted(dates,side='left')-1
    fresh=(pos>=0)&((dates-a.index[pos.clip(0)]).days<=7)
    return a.to_numpy()[pos.clip(0)]&fresh[:,None]

from asof import reg_us as asof_us

def columns(df,dates,ids):
    # Columns follow a fixed sorted listing order to avoid tie-breaking drift.
    i=dates.get_indexer(df.date)
    j=ids.get_indexer(df.key)
    keep=(i>=0)&(j>=0)
    assert not df.loc[keep].duplicated(['date','key']).any()
    for k in FIELDS+['adj','split','dist']:
        a=np.full((len(dates),len(ids)),np.nan)
        a[i[keep],j[keep]]=df[k].to_numpy(dtype=float)[keep]
        yield a

def indicators(arr):
    o,h,l,c,v,adj,sp,dist=arr
    geom=(np.isfinite(o)&np.isfinite(h)&np.isfinite(l)&np.isfinite(c)&(l>0)&
          (l<=np.minimum(o,c))&(h>=np.maximum(o,c)))
    vol=np.isfinite(v)&(v>=0)&(v==np.floor(v))
    trad=geom&vol&(v>0)
    adv=roll(np.where(geom&vol,c*v,np.nan),21)
    # Same strict subtest as 01 for comparison. Missing data are never zero-filled.
    strict=roll(np.where(trad,c*v,np.nan),21)
    events=np.isfinite(dist)&np.isfinite(sp)&(dist>=0)&(sp>0)
    ret=np.full_like(c,np.nan)
    with np.errstate(divide='ignore',invalid='ignore'):
        ref=adj[1:]/adj[:-1]-1
        nominal=(c[1:]+dist[1:])/c[:-1]-1
    check=events[1:]&(sp[1:]==1)&trad[1:]&trad[:-1]&np.isfinite(ref)
    diff=check&(np.abs(ref-nominal)>.0075)
    # Ambiguous split basis: break the window. No inference from post-event prices.
    ret[1:]=np.where(check&~diff,nominal,np.nan)
    liquid=trad&(adv>=C['adv_min'])
    ready=liquid&np.isfinite(roll(ret,252))&(roll(ret,21,'std')>0)
    spread=costs(dict(high=np.where(trad,h,np.nan),low=np.where(trad,l,np.nan),
      close=np.where(trad,c,np.nan),div=dist,split=sp))['spread_bps']
    return dict(observed=trad,adv=adv,liquid=liquid,strict=trad&(strict>=C['adv_min']),
        complete=ready,spread=spread,ret=ret,valid_events=trad&events,dividends=trad&(dist>0),
        splits=trad&np.isfinite(sp)&(sp!=1),mismatch=np.vstack([np.zeros((1,c.shape[1]),bool),diff]))

def clone(z,t,ids):
    ok=z['check'][t]
    if t<252 or not ok.any():return np.empty(0,int)
    return winners(z['ret'][t-62:t+1],z['adv'][t],ok,ids.to_numpy())[0]

def check_prefix(arr,d,ids,external,full):
    # Verify a representative cross-section through the very same filters.
    for cut in [d.searchsorted('2022-05-04'),d.searchsorted('2025-08-01')]:
        for mutate in [False,True]:
            short=[]
            for a in arr:
                b=a.copy() if mutate else a[:cut+1].copy()
                if mutate:b[cut+1:]=0
                short.append(b)
            result=indicators(short)
            for k in result:
                np.testing.assert_allclose(full[k][:cut+1],result[k][:cut+1],rtol=0,atol=0,equal_nan=True)
            result['check']=result['complete']&external[:len(short[0])]
            assert np.array_equal(clone(result,cut,ids),clone(full,cut,ids))

def process(name,tbl,evid,market):
    cal=sessions('XNYS' if name=='USA' else 'XETR')
    ids=pd.Index(sorted(tbl.key.unique()))
    use=cal>=DAY
    assert len(ids) and C['adv_min']==1000000.
    print(name,len(ids),len(cal),flush=True)
    windows=[];detail=[];summary=[];pieces=[]
    # Chunk by ticker to bound rolling allocations. Preserve the whole cross-section for clones.
    for offset in range(0,len(ids),240):
        names=ids[offset:offset+240]
        a=list(columns(tbl[tbl.key.isin(names)],cal,names))
        indicators0=indicators(a)
        ref=evid(cal,names)
        indicators0['check']=indicators0['complete']&ref
        check_prefix(a,cal,names,ref,indicators0)
        flags={k:v for k,v in indicators0.items() if v.dtype==bool}
        flags.update(reference=ref&flags['observed'],ref_liquid=ref&flags['liquid'],
                     cost_usable=flags['check']&np.isfinite(indicators0['spread']))
        part=pd.DataFrame({k:v[use].sum(0) for k,v in flags.items()},index=names)
        part['source']=market.reindex(names).values
        detail.append(part)
        windows.append(pd.DataFrame({k:v.sum(1) for k,v in flags.items()},index=cal))
        pieces.append({k:indicators0[k] for k in ['ret','adv','check','strict']})
        if name=='TR':
            pieces[-1].update({'close':a[3],'volume':a[4]})
    summary=pd.concat(detail)
    summary.index.name='key'
    summary.to_parquet(P/(name+'_series.parquet'))
    counts=sum(windows)[use].copy()
    counts.index.name='date'
    z={k:np.column_stack([p[k] for p in pieces]) for k in pieces[0]}
    if name=='TR':
        np.savez_compressed(P/'tr_check.npz',dates=cal.values,keys=ids.to_numpy(dtype=str),
            **{k:z[k] for k in ['close','volume','strict','adv']})
    # Clone screening on all sessions, not only on a favorable weekday.
    keep=np.zeros_like(z['check'])
    for t in np.flatnonzero(use&z['check'].any(1)):
        keep[t,clone(z,t,ids)]=True
    counts['after_clones']=keep[use].sum(1)
    counts.to_csv('results/'+name+'_daily.csv')
    totals=counts.groupby(counts.index.year).median()
    totals.index.name='year'
    totals.to_csv('results/'+name+'_byyear.csv')
    return dict(universe=name,inventory=len(ids),has_bars=int((summary.observed>0).sum()),
        has_liquidity=int((summary.liquid>0).sum()),ever_ref=int((summary.reference>0).sum()),
        med_adv=float(counts.liquid.median()),last_adv=int(counts.liquid.iloc[-1]),
        med_adv_2026=float(counts.loc['2026','liquid'].median()),
        med_ref_liquid=float(counts.ref_liquid.median()),med_history=float(counts.complete.median()),
        ever_ready=int((summary.check>0).sum()),med_ready=float(counts.check.median()),
        med_after_clones=float(counts.after_clones.median()),max_after_clones=int(counts.after_clones.max()),
        n_clones=int((counts.check-counts.after_clones).sum()),
        bars=int(summary.observed.sum()),bars_event_feed=int(summary.valid_events.sum()),
        dividends=int(summary.dividends.sum()),split_days=int(summary.splits.sum()),diff75=int(summary.mismatch.sum()))

def main():
    require()
    tr1,tr=tr_snapshot()
    meta=pd.read_parquet(P/'chart_meta.parquet')
    y=pd.read_parquet(P/'chart_prices.parquet')
    w=pd.read_csv(archive('Perseo_W17').open('W17/privato/universo.csv'))
    eu=pd.read_parquet(P/'xeta.parquet')
    items=meta[meta.src.eq('OLC')&meta.snapshot_status.isin(['ADMITTED','INSUFFICIENT_OBSERVED_HISTORY'])].copy()
    # Protect against symbol reuse preceding the current listing.
    assert items.key.is_unique
    t=y[y.rid.isin(items.rid)].merge(items[['rid','key','snapshot_listing']],on='rid',validate='m:1')
    valid=t.date>=pd.to_datetime(t.snapshot_listing,errors='raise')
    br=int((~valid).sum())
    t=t[valid].drop(columns='snapshot_listing')
    # Structural reference only: a venue observation never certifies TR.
    eu_flag=lambda days,ids:asof_eu(days,ids,eu)
    label=items.set_index('key').src
    core=set(w.loc[w.market=='TR','isin'])
    r=[]
    r.append(process('TR',t[t.key.isin(core&tr)],eu_flag,label))
    r.append(process('EU',t,eu_flag,label))
    q=pd.read_parquet(P/'us_sources.parquet')
    u=meta.loc[meta.src=='W18_USA',['rid','key','src']]
    aux=y[y.rid.isin(u.rid)].merge(u,on='rid',validate='m:1')
    q=q.loc[~q.dup].rename(columns={'symbol':'key'})
    q=q[q.date.isin(sessions('XNYS'))]
    all_us=pd.concat([q,aux],ignore_index=True)
    # Fixed single source per identifier. No splice across providers.
    order=['W18_USA','YFcache','us_prices','US2021','us_old']
    sel=all_us[['key','src']].drop_duplicates().copy()
    sel['rank']=sel.src.map(dict(zip(order,range(len(order)))))
    sel=sel.sort_values('rank').drop_duplicates('key').set_index('key').src
    all_us=all_us[all_us.src==all_us.key.map(sel)]
    h=pd.read_parquet(P/'sec_reports.parquet')
    dead=pd.read_parquet(P/'sec_terminations.parquet')
    us_flag=lambda days,ids:asof_us(days,ids,h,dead)
    r.append(process('USA',all_us,us_flag,sel))
    pd.DataFrame(r).to_csv('results/quality.csv',index=False)
    audit=dict(tr_isins=len(tr),tr_archive=len(tr1),tr_symmetric_diff=len(tr^tr1),
       tr_orig=len(core),tr_new_snapshot_missing=len(core-tr),tr_orig_no_olc=len(core-set(items.key)),
       eu_no_olc=len(set(w.loc[w.market=='EU','isin'])-set(items.key)),
       xeta_historical_only_no_prices=len(set(eu.loc[eu.observed_active,'isin'])-set(items.key)),
       xeta_dated_terminations_with_price=int(dead_match(eu,items)),bars_before_current_listing=br,
       us_ambiguous=int((h[h.FUND_TICKER_SYMBOL.isin(sel.index)].groupby('FUND_TICKER_SYMBOL').SERIES_ID.nunique()>1).sum()),
       us_known_from_sec=int(h[h.FUND_TICKER_SYMBOL.isin(sel.index)].FUND_TICKER_SYMBOL.nunique()),
       us_terminated_price_candidate=int(h[h.FUND_TICKER_SYMBOL.isin(sel.index)&h.SERIES_ID.isin(dead.SERIES_ID)].SERIES_ID.nunique()),
       us_source_counts=sel.value_counts().to_dict())
    Path('results/links.json').write_text(json.dumps(audit,indent=2)+'\n')
    print(r,audit)
def dead_match(eu,items):
    return eu.loc[eu.termination.between('2020-01-01',END)&eu['isin'].isin(items.key),'isin'].nunique()
if __name__=='__main__':main()
