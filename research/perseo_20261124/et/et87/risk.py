"""ET87. Build the pseudo-live probabilities before any test scoring."""
from pathlib import Path
import numpy as np,pandas as pd,sys,gzip
from sklearn.linear_model import LogisticRegression
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent/'et79'))
import core79 as z
from types import SimpleNamespace as NS
M=z.M
O=H/'out';O.mkdir(exist_ok=True)
K=['market','date']
F=['log_vol','vol_ratio','mom21','mom63','downside','drawdown']
def write(data,key):
    pd.DataFrame(data).to_csv(O/(key+'.csv'),index=False,float_format='%.17g')
def read(key):return pd.read_csv(O/(key+'.csv'),float_precision='round_trip')
def pack(df,key):
    raw=df.to_csv(index=False,float_format='%.17g').encode()
    b=gzip.compress(raw,compresslevel=6,mtime=0)
    if len(b)>380000:
        h=len(df)//2;pack(df.iloc[:h],key+'_a');pack(df.iloc[h:],key+'_b')
    else:(O/(key+'.csv.gz')).write_bytes(b)
def unpack(key):
    return pd.concat([pd.read_csv(x,float_precision='round_trip') for x in sorted(O.glob(key+'*.csv.gz'))],ignore_index=True)
def quarter(dt):return str(pd.Period(dt,freq='Q').start_time.date())
def features(h,n):
    assert h.shape[0]==64 and n<=h.shape[1]
    d=np.diff(np.log(np.where(np.isfinite(h)&(h>0),h,np.nan)),axis=0)
    ref=d[:,:n];enough=np.isfinite(ref).sum(1)>=10
    med=np.full(63,np.nan);med[enough]=np.nanmedian(ref[enough],axis=1)
    r=d-med[:,None];cnt=np.isfinite(r).sum(0);c21=np.isfinite(r[-21:]).sum(0)
    ok=(cnt>=42)&(c21>=14)
    x=np.full((h.shape[1],6),np.nan)
    rr=r[:,ok];s=np.maximum(1.e-6,np.nanstd(rr,axis=0,ddof=1))
    v=np.maximum(1.e-6,np.nanstd(rr[-21:],axis=0,ddof=1))
    y=np.nan_to_num(rr);neg=(np.minimum(y,0)**2).sum(0);sq=(y*y).sum(0)
    a=np.vstack([np.zeros(ok.sum()),y.cumsum(0)])
    x[ok]=np.c_[np.log(s), np.log(v/s),y[-21:].sum(0)/s/np.sqrt(c21[ok]),y.sum(0)/s/np.sqrt(cnt[ok]),
                 np.divide(neg,sq,out=np.zeros_like(sq),where=sq>0),(np.maximum.accumulate(a,axis=0)-a).max(0)]
    assert np.array_equal(ok,np.isfinite(x).all(1))
    return x,ok,cnt,c21
def panel():
    db,meta=z.panel()
    pd.testing.assert_frame_equal(meta.fillna(''),z.read('coverage').fillna(''),check_dtype=False)
    for m in M:
        raw=z.carica(m);names=pd.Index(raw['names']);day=pd.DatetimeIndex(raw['dates'])
        for t in (a for a in db.values() if a.m==m):
            t.n=len(t.ix);t.names=t.ix.append(pd.Index([a for a in t.selected if a not in t.ix]))
            t.slots=t.names.get_indexer(t.selected)
            ids=names.get_indexer(t.names);assert ids.min()>=0 and t.names.is_unique
            assert len(set(t.slots))==2 and t.slots.min()>=0
            start=day.get_loc(t.dt);assert start>=64 and day[start-1]<pd.Timestamp(t.dt)
            assert t.prev<t.dt and (t.g.input_utc_proxy<t.g.decision_utc_proxy).all()
            t.xday=str(day[start-1].date())
            t.window=raw['close'][start-64:start,ids].astype(float)
            t.fx,t.ok,t.obs,t.obs21=features(t.window,t.n)
            # Outcomes used only in matured training sections in this module.
            t.label=None
            if t.fit:
                t.label=(t.y-np.median(t.y[t.V])<=-.05).astype(float)
    return db
def train(hist,q):
    chunks=[];latest=[]
    for t in hist:
        if not isinstance(t.end,str) or t.end>=q:continue
        if not t.fit:continue
        mask=t.V&t.ok[:t.n]
        if mask.any():
            chunks.append((t.fx[:t.n][mask],t.label[mask],np.full(mask.sum(),1/float(mask.sum()))))
            latest.append(t.end)
    assert len(chunks)>=12 and max(latest)<q
    x,y,w=map(np.concatenate,zip(*chunks));w/=len(chunks)
    mu=w@x;sd=np.sqrt(w@((x-mu)**2));sd[sd<1e-12]=1.
    a=np.clip((x-mu)/sd,-5,5)
    b=dict(base=float(w@y),dates=len(chunks),cases=len(x),last=max(latest),mu=mu,sd=sd)
    for name,k in [('vol',1),('full',6)]:
        if y.min()==y.max():b[name]=None
        else:
            model=LogisticRegression(C=10.,fit_intercept=True,solver='lbfgs',tol=1e-11,max_iter=600)
            model.fit(a[:,:k],y,sample_weight=w)
            assert model.n_iter_[0]<600
            b[name]=np.r_[model.intercept_,model.coef_[0]]
    return NS(**b)
def forecast(t,b):
    v=np.clip((t.fx-b.mu)/b.sd,-5,5)
    d=dict(freq=np.full(len(v),b.base))
    for model in ['vol','full']:
        beta=getattr(b,model)
        p=np.full(len(v),np.nan)
        p[t.ok]=b.base if beta is None else 1/(1+np.exp(-beta[0]-v[t.ok,:len(beta)-1]@beta[1:]))
        values=p[:t.n][t.ok[:t.n]]
        lim=max(.25,np.quantile(values,.9)) if len(values)>=20 else np.inf
        d[model]=p;d[model+'_cut']=lim;d[model+'_flag']=p>=lim
        candidates=[j for j in t.slots if p[j]>=lim]
        j=max(candidates,key=lambda i:p[i]) if candidates else None
        d[model+'_chosen']=np.arange(len(v))==j if j is not None else np.zeros(len(v),bool)
    return d
def main():
    db=panel();allrows=[];selected=[];fits=[];clock=[];cand=[]
    frozen=pd.read_csv(H.parent/'et84/out/decisions.csv').query("model=='aug'").set_index(K)
    for m in M:
        times=[t for t in db.values() if t.m==m]
        for q in sorted({quarter(t.dt) for t in times if t.dt>='2022'}):
            b=train(times,q)
            prefix=[t for t in times if isinstance(t.end,str) and t.end<q]
            short=train(prefix,q)
            err=max(np.max(np.abs(getattr(short,k)-getattr(b,k))) for k in ['mu','sd','vol','full'])
            assert err<1.e-12
            fits.append(dict(market=m,quarter=q,n_dates=b.dates,cases=b.cases,last=b.last,freq=b.base,fit_diff=err,
                       **dict(zip(['intercept']+F,b.full)),v0=b.vol[0],v1=b.vol[1],
                       **{'mean_'+k:x for k,x in zip(F,b.mu)},**{'sd_'+k:x for k,x in zip(F,b.sd)}))
            for t in times:
                if quarter(t.dt)!=q:continue
                info=dict(market=m,date=t.dt,month=t.mo)
                d=forecast(t,b)
                frame=pd.DataFrame(dict(**info,ticker=t.names,position=np.where(np.arange(len(t.names))<t.n,np.arange(1,len(t.names)+1),0),
                            observed=t.obs,last21=t.obs21,ok=t.ok,**d))
                orig=frame.iloc[:t.n]
                allrows.append(orig[['market','date','ticker','position','ok','vol','full','vol_flag','full_flag']])
                people=frame.iloc[t.slots].copy()
                people['slot']=[0,1];people[F]=t.fx[t.slots]
                selected.append(people)
                swap=frozen.loc[m,t.dt]
                if swap.pick:
                    j=t.names.get_loc(swap.challenger); cand.append(frame.iloc[j].to_dict())
                # Poison current outcomes and remove all immature rows from training.
                assert t.xday<t.dt and b.last<q
                from copy import copy
                current=copy(t)
                current.y=np.full_like(t.y,-999.)
                current.held=np.full_like(t.held,999.)
                current.label=None
                current.fit=False
                check=forecast(current,short)
                for k,v in d.items():np.testing.assert_allclose(v,check[k],atol=1e-12,rtol=0,equal_nan=True)
                clock.append(dict(**info,last_close=t.xday,latest_plan=t.g.plan_known.max(),cut=q,last_mature=b.last,
                     size=t.n,n_pred=int(t.ok[:t.n].sum()),holders=int(t.ok[t.slots].sum()),fallback=t.arch))
    p=pd.concat(selected,ignore_index=True)
    assert len(p)==348 and not p.duplicated(K+['ticker']).any()
    assert p.groupby(K).full_chosen.sum().max()<=1
    write(p,'signals');write(clock,'clock');write(fits,'model');write(cand,'challenger')
    pack(pd.concat(allrows,ignore_index=True),'probability')
    print(p.groupby('market')[['ok','full_flag','full_chosen','vol_chosen']].sum())
if __name__=='__main__':main()
