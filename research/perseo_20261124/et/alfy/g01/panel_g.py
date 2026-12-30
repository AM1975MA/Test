"""Separate retrospective research views. No tradable history is asserted."""
import numpy as np
import polars as pl
import pandas as pd
import exchange_calendars as ec
from pathlib import Path
import json, hashlib, zipfile
from src.features import features,transforms,roll
from src.costs import costs
from src.universe import winners
from src.targets import pca_basis
from src.validation import folds
from noise_g import green,LEVELS
from src.data import prev
from os import environ
D=Path('../d01/private')
E=Path('../e01/private')
P=Path('private')
R=Path('results')
MIN=min(LEVELS)
views=['RESEARCH','STRESS']
def audit(eu=True):
    green()
    with zipfile.ZipFile(Path(environ.get('ARCHIVE_DIR','/mnt/data'))/'Alfy_01D.zip') as z:
        hashes={l[66:]:l[:64] for l in z.read('SHA256.txt').decode().splitlines()}
    f=pd.read_csv(E/'inputs.csv')
    files={D/name.split('/',1)[1]:hashes[name] for name in hashes if name.startswith('private/') and name.split('/')[1] in
           ['USA_research_D.parquet','XETRA_research_D.parquet','USA_exit_history.parquet','USA_splits.csv','USA_terminal.csv','USA_exit_priority.csv','USA_cash.parquet']}
    assert len(files)==7
    for row in f[f.name.isin(['private/db.parquet','private/xeta.parquet'])].itertuples():
        if eu:files[P/Path(row.name).name]=row.sha256
    for name in ['scale.csv','private/USA_log.csv']:files[D.parent/name]=hashes[name]
    for line in Path('../f01/SHA256.txt').read_text().splitlines():
        files[Path('../f01')/line[66:]]=line[:64]
    a=json.loads(Path('../e01/results/gate01E.json').read_text())
    assert not a['allow_02']
    for k,v in a['sha256'].items():files[Path('../e01')/k]=v
    for file,h in files.items():
        with file.open('rb') as z:assert hashlib.file_digest(z,'sha256').hexdigest()==h,file
    for name in ('USA','XETRA'):
        assert pl.scan_parquet(D/(name+'_research_D.parquet')).select(pl.col('approved_for_model').fill_null(True).sum()).collect().item()==0
    return len(files)
def calendar(us):
    return ec.get_calendar('XNYS' if us else 'XETR').sessions_in_range('2019-01-01','2026-11-02')
def lag_flags(mask,n):
    r=np.cumsum(mask,axis=0,dtype=np.int32)
    r[n:]-=r[:-n].copy()
    return r>0
def euro_filter(d,ids):
    # End of month + 32 days as research lag. Skip old or ambiguous identifiers.
    a=pd.read_parquet(P/'db.parquet')
    a['end']=a.period_end.dt.to_period('M').dt.to_timestamp('M')
    a['risk']=a.name.str.contains(r'(?i)leverag|inverse|short|bear|bull\b|ultra|[23]\s*x\b|\bx\s*[23]|[-−]1x|double daily|daily lev|\blev\b|gehebel|\b2i\b',na=True)
    a['ok']=~a.risk&~a.conflict&a.name.str.len().gt(1)
    g=a.groupby(['end','key']).ok.all().unstack().reindex(columns=ids).eq(True)
    pos=(g.index+pd.Timedelta(days=32)).searchsorted(d,side='right')-1
    recent=(pos>=0)&((d-g.index[pos.clip(0)]).days<=100)
    return g.to_numpy()[pos.clip(0)]&recent[:,None]
def as_mat(evt,ids,d,k='ticker',date='date'):
    a=np.zeros((len(d),len(ids)),bool)
    i=d.get_indexer(pd.to_datetime(evt[date]))
    j=ids.get_indexer(evt[k])
    ok=(i>=0)&(j>=0)
    a[i[ok],j[ok]]=True
    return a
def archived_prices():
    rows=[]
    for r in pd.read_csv(Path('../f01/results/scale_audit.csv')).itertuples():
        if r.key=='scale_current':continue
        data=(Path('../f01/private/web')/r.key).read_bytes()
        assert hashlib.sha256(data).hexdigest()==r.sha256
        v=json.loads(data)
        assert v['query_execution_status']=='Success' and len(v['rows'])<1000
        rows.extend([dict(snapshot=r.key,**k) for k in v['rows']])
    z=pd.DataFrame(rows).rename(columns={'act_symbol':'ticker'})
    z.date=pd.to_datetime(z.date)
    for k in ['open','high','low','close','volume']:z[k]=z[k].astype(float)
    z.to_csv(P/'basis_snapshots.csv',index=False)
    assert z.groupby(['ticker','date']).snapshot.nunique().min()>=2
    z=z.drop(columns='snapshot').drop_duplicates()
    assert len(z)==12 and not z.duplicated(['ticker','date']).any()
    return z
def terminal_matches():
    t=pd.read_csv(D/'USA_terminal.csv',parse_dates=['day'])
    q=pd.read_parquet(D/'USA_cash.parquet')
    a=t.merge(q,left_on=['key','day'],right_on=['key','date'],validate='1:1')
    # A final settlement cannot also be a dividend while selling the same share.
    sel=np.isclose(a.official_settlement,a.research_amount,atol=.00001,rtol=1.e-5)&a.quality.eq('issuer_close')
    return a.loc[sel,['key','day','official_close','settlement_day','official_settlement','research_amount','document']]
def load(us):
    d=calendar(us)
    key='ticker' if us else 'isin'
    cols=['date',key,'open','high','low','close','volume','adv21','source_code']
    cols+=['screen_research','cash_conflict','cash_research_D','post_cutoff_scale','split_in_253','split_reported'] if us else ['ready','tr','split','dist','ret_research','ready_sensitivity','event_gap','split_window']
    f=pl.read_parquet(D/('USA_research_D.parquet' if us else 'XETRA_research_D.parquet'),columns=cols)
    ids=pd.Index(sorted(f[key].unique().to_list()))
    i=d.get_indexer(pd.DatetimeIndex(f['date'].to_numpy()))
    j=ids.get_indexer(f[key].to_numpy())
    assert min(i)>=0 and min(j)>=0 and np.unique(i*len(ids)+j).size==len(i)
    shape=len(d),len(ids)
    def mat(col,fill=np.nan,dtype=float):
        a=np.full(shape,fill,dtype=dtype)
        v=f[col]
        a[i,j]=v.fill_null(fill).to_numpy() if dtype!=float else v.to_numpy()
        return a
    o,h,l,c,v=[mat(col) for col in ['open','high','low','close','volume']]
    src=mat('source_code',-1,np.int8)
    valid=np.isfinite(o+h+l+c+v)&(l>0)&(l<=np.minimum(o,c))&(h>=np.maximum(o,c))&(v>0)
    adv=mat('adv21')
    vol_pass=(adv>=MIN)&np.isfinite(adv)
    kill=np.zeros(shape,bool)
    end_px=np.full(shape,np.nan)
    block=np.zeros(shape,bool)
    if us:
        member=mat('screen_research',False,bool)
        raw_cash=mat('cash_research_D')
        # Event list, not a fully observed daily dividend series. Sum registered
        # flows only. A null record is never converted into a certified zero.
        flow=np.where(np.isfinite(raw_cash),raw_cash,0.)
        issue=mat('cash_conflict',False,bool)|mat('post_cutoff_scale',False,bool)
        split=np.isfinite(mat('split_reported'))
        events=pd.read_csv(D/'USA_splits.csv')
        split|=as_mat(events[events.status.eq('confirmed')],ids,d,'key','effective')
        for old,new,date in [('NUSI','QQQH','2025-02-21'),('LOWC','NZAC','2022-04-22')]:
            if old in ids:valid[d>=date,ids.get_loc(old)]=False
            if new in ids:
                valid[d<date,ids.get_loc(new)]=False
                split[d==date,ids.get_loc(new)]=True
        # F-2. At a mixed-unit seam exclude the transition without attributing
        # any future split to an earlier date. There is no retroactive adjustment.
        seam=np.zeros(shape,bool)
        for ticker in ('MBS','AOHY','CARY'):
            seam[d==pd.Timestamp('2026-10-12'),ids.get_loc(ticker)]=True
        # Incoming 01D units change from 12 October. Keep the affected history
        # out of selection. Restore only actual open-to-open label observations
        # directly from at least two agreeing archived provider snapshots.
        repaired=np.zeros(shape,bool)
        r=archived_prices()
        ii=d.get_indexer(r.date)
        jj=ids.get_indexer(r.ticker)
        assert (ii>=0).all() and (jj>=0).all()
        r['ratio']=o[ii,jj]/r.open
        r['unit']=np.rint(r.ratio)
        for k,raw in [('open',o),('close',c),('high',h),('low',l)]:
            assert (abs(raw[ii,jj]/r[k]/r.unit-1)<.002).all()
        assert (abs(v[ii,jj]*r.unit/r.volume-1)<.01).all()
        assert ((r.unit>1)==(r.date>='2026-10-12')).all()
        r['old_open']=o[ii,jj]
        r['old_volume']=v[ii,jj]
        r.to_csv(P/'price_basis.csv',index=False)
        repaired[ii,jj]=r.unit.gt(1).to_numpy()
        o[repaired]=np.nan
        o[ii,jj]=np.where(r.unit.gt(1),r.open,r.old_open)
        # This recovery affects labels only. Raw panel columns remain intact on disk.
        issue|=np.maximum.accumulate(seam,axis=0)
        payout=terminal_matches()
        payout.to_csv(P/'final_payments.csv',index=False)
        final=as_mat(payout,ids,d,'key','day')
        flow[final]=0. # Settlement amount is retained separately, never accrued in addition to the market price.
        # Unchanged units on the last trading day. Exclude from subsequent signals.
        # A scheduled sale at that day's open remains observable.
        term=pd.read_csv(E/'USA_899_E.csv',keep_default_na=False,na_values=[''])
        dead=term[term.reconciled_day_E.notna()&~term.review_identity&~term.ambiguous_symbol].copy()
        dead=dead[~dead.key.duplicated(keep=False)&dead.key.isin(ids)]
        stop=d.get_indexer(pd.to_datetime(dead.reconciled_day_E))
        jj=ids.get_indexer(dead.key)
        assert np.all(stop>=0)
        # Last trade, not a liquidation payment. Sell only in outcome accounting
        # if a documented closure intervenes and close is on the same scale.
        kill[stop,jj]=True
        compatible=np.abs(c[stop,jj]/dead.reconciled_E.to_numpy()-1)<.0015
        closure=dead.kind.eq('closure').to_numpy()|dead.evidenced_last_price.notna().to_numpy()
        compatible&=closure&valid[stop,jj]
        end_px[stop[compatible],jj[compatible]]=c[stop[compatible],jj[compatible]]
        # Rows that have no matching strict identity remain unknown when a
        # terminal payout is reached. Mark end of observation on the event only.
        kill|=final
        for row in payout.itertuples():
            if row.key in ids and row.day in d:
                i0=d.get_loc(row.day)
                j0=ids.get_loc(row.key)
                if valid[i0,j0] and abs(c[i0,j0]/row.official_close-1)<.0015:
                    end_px[i0,j0]=c[i0,j0]
        member&=~np.maximum.accumulate(kill,axis=0)
        valid&=(src!=4)
        bad=((src>0)&(src!=3))|issue|split
        q=pd.read_parquet(E/'provider_switches.parquet')
        bad|=as_mat(q,ids,d)
        vj=pd.read_csv(E/'June_listings.csv')
        bad|=as_mat(vj[vj['switch']],ids,d)
        vol_alt=mat('split_in_253',False,bool)
        base_ret=None
        tr=None
    else:
        # In 01C ready contained the EUR 1m decision. Rebuild historical membership
        # and verify it before extending the lower edge. Keep event flags independent.
        snapshot=np.load(P/'xeta_mask.npz')
        assert np.array_equal(snapshot['dates'],d.to_numpy())
        col=pd.Index(snapshot['ids']).get_indexer(ids)
        assert np.all(col>=0)
        ref=snapshot['mask'][:,col]
        saved=mat('ready',False,bool)
        raw_r=mat('ret_research')
        rebuild=ref&(adv>=1e6)&valid&np.isfinite(roll(raw_r,252))&(roll(raw_r,21,'std')>0)
        dif=np.count_nonzero(saved!=rebuild)
        print('Xetra readiness',saved.sum(),rebuild.sum(),dif,flush=True)
        assert not dif
        member=ref&euro_filter(d,ids)
        raw_cash=mat('dist')
        flow=raw_cash
        issue=~np.isfinite(flow)|(flow<0)
        split=mat('split')!=1
        scales=pd.read_csv('../d01/scale.csv')
        split|=as_mat(scales,ids,d,'key','first_new_unit')
        bad=np.isin(src,[1,3,6,7])|issue|split
        vol_alt=mat('event_gap',True,bool)|mat('split_window',True,bool)
        assert np.array_equal(saved&~vol_alt,mat('ready_sensitivity',False,bool))
        base_ret=raw_r
        tr=mat('tr',False,bool)
    del f
    clean=valid&~split&~issue
    with np.errstate(divide='ignore',invalid='ignore'):
        r=(c+flow)/prev(c)-1
    if base_ret is not None:
        hit=np.isfinite(base_ret)&clean
        np.testing.assert_allclose(r[hit],base_ret[hit],atol=1e-8)
        r=base_ret
    r[~clean|~np.vstack([np.zeros((1,len(ids)),bool),valid[:-1]])|(np.abs(r)>=.25)]=np.nan
    check=roll(np.where(valid,c*v,np.nan),21)
    ready=member&vol_pass&valid&np.isfinite(check)&(check>=MIN)&~lag_flags(~np.isfinite(r),252)
    ready[:252]=False
    assert np.allclose(check[ready],adv[ready],rtol=1e-7)
    risk=lag_flags(bad,253)|vol_alt
    # Split days are removed from both histories. No backward change to volume.
    p=dict(check_adv=check,open=o,high=h,low=l,close=c,volume=v,ret=r,split=np.ones(shape,dtype=np.int8),div=flow,adv=adv,
        valid=valid,clean=clean,bad=bad,kill=kill,end_px=end_px,ready=ready,stress=ready&~risk,d=d,ids=ids,tr=tr)
    if us:
        p['outcome_clean']=clean|(repaired&valid&~split&np.isfinite(flow))
    return p
def add_features(p):
    x=features(p)
    # Pairs with unknown events or non-trading bars have no cost estimate.
    quotes={k:np.where(p['valid'],p[k],np.nan) for k in ['high','low','close']}
    co=costs({**quotes,'div':p['div'],'split':p['clean'].astype(np.int8)})
    for a in x.values():
        p['ready']&=np.isfinite(a)
    p['ready']&=(x['sd21']>0)&(x['sd63']>0)
    p['stress']&=p['ready']
    p['feat']=x
    p['costs']=co
    return p
