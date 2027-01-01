"""X7G. Unità temporale = seduta di borsa locale."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata,t as student
from sklearn.linear_model import Ridge
from model import stdrank,dot
assert __debug__
P=Path('x7g/out');Q=Path('private7g')
for d in (P,Q):d.mkdir(exist_ok=True,parents=True)
def save(x,f):
    pd.DataFrame(x).to_csv(P/(f+'.csv'),index=False,float_format='%.12g')
def forecast(delta,states,h,check=False):
    # Produzione prima di leggere la realizzazione di t, senza stime globali.
    n=len(delta);lag=1+h+21
    known=pd.Series(delta).shift(lag)
    l=known.rolling(126,min_periods=63).mean().to_numpy()
    idx=np.arange(n)[:,None]-lag-np.arange(0,126,h)[None,:]
    u=np.where(idx>=0,delta[idx.clip(min=0)],np.nan)
    cnt=np.isfinite(u).sum(1)
    alt=np.where(2*cnt>=u.shape[1],np.nansum(u,axis=1)/np.maximum(cnt,1),np.nan)
    x=np.column_stack([l,states])
    v=np.isfinite(x).all(axis=1)
    out=np.full((n,2),np.nan);log=[]
    for t in range(0,n,21):
        ids=np.arange(t-lag,-1,-h)
        ids=ids[v[ids]&np.isfinite(delta[ids])]
        if len(ids)<24:continue
        assert (np.diff(ids)<=-h).all() and ids.max()+1+h<=t-21
        test=np.arange(t,min(n,t+21));test=test[v[test]]
        if not len(test):continue
        a=x[ids];u=a.mean(0);s=a.std(0);s[s<1e-10]=1.
        a=(a-u)/s;b=delta[ids];z=(x[test]-u)/s
        model=Ridge(alpha=float(len(ids)),solver='cholesky').fit(a,b)
        out[test,0]=model.predict(z);out[test,1]=b.mean()
        if check:
            w=np.linalg.solve(a.T@a+np.eye(4)*len(ids),a.T@(b-b.mean()))
            np.testing.assert_allclose(z@w+b.mean(),out[test,0],atol=1.e-9)
        log.append((t,len(ids),ids.max(),t-1-h-ids.max()))
    return pd.DataFrame(dict(L=l,S=alt,K=out[:,0],storica=out[:,1])),log

def calc(x,w,valid,states,y,h,check=False):
    n=w.sum(1);z=stdrank(y,w);complete=(np.isfinite(y)|~w).all(1)
    z[~complete]=np.nan
    a=x[:,:,3];b=x[:,:,0]
    f=np.where(valid,dot(a,z,n),np.nan);m=np.where(valid,dot(b,z,n),np.nan)
    d=f-m
    f0=valid&np.isfinite(states[:,0])
    fc,log=forecast(d,states,h,check)
    for name in ['L','S','K','storica']:
        fc.loc[~f0,name]=np.nan
    fc['R']=np.where(f0,states[:,0],np.nan)
    if check:
        for i in np.quantile(np.arange(len(y)),[.50,.77,.94]).astype(int):
            poison=d.copy();poison[i-h-21:]=123.
            trunc=forecast(poison[:i+1],states[:i+1],h)[0]
            trunc.loc[~f0[:i+1],:]=np.nan
            np.testing.assert_allclose(trunc,fc.iloc[:i+1,:4],atol=1.e-10,equal_nan=True)
            window=d[max(0,i-h-21-126):i-h-21]
            if np.isfinite(window).sum()>=63 and f0[i]:
                np.testing.assert_allclose(fc.L.iloc[i],np.nanmean(window),atol=1e-11)
    fc['F']=f;fc['M']=m;fc['D']=d
    # Condizioni e rendimenti mancanti non modificano la scelta salvata.
    fc['N']=n
    avg=np.sum(np.where(w,y,0.),axis=1)/n.clip(min=1)
    for name,signal in [('F',a),('M',b)]:
        j=np.where(w,signal,-np.inf).argmax(1)
        fc['top'+name]=np.where(np.isfinite(d),y[np.arange(len(y)),j],np.nan)
    fc['avg']=np.where(np.isfinite(d),avg,np.nan)
    for k in ['L','S','K','R']:
        sel=fc[k].to_numpy()
        fc['ic'+k]=np.where(np.isfinite(sel),np.where(sel>0,f,m),np.nan)
        fc['top'+k]=np.where(np.isfinite(sel),np.where(sel>0,fc.topF,fc.topM),np.nan)
    return fc,log
