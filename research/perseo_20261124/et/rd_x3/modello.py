"""X3. Regressioni mobili a pannelli contigui per ETF, senza stime globali."""
from pathlib import Path
import numpy as np,pandas as pd
from scipy.stats import rankdata
from sklearn.linear_model import Ridge
P=Path('out');Q=Path('privati')
for q in (P,Q):q.mkdir(exist_ok=True)
assert __debug__
def sposta(x,d):
    y=np.full_like(x,np.nan,dtype=float)
    if d>0:y[d:]=x[:-d]
    if d<0:y[:d]=x[-d:]
    return y
def ratio(a,b):
    return np.divide(a,b,out=np.full_like(a,np.nan,dtype=float),where=(a>0)&(b>0)&np.isfinite(b)&np.isfinite(a))-1
def build(o,c,div,local,foreign):
    cc=ratio(c+div,sposta(c,1))
    v21=pd.DataFrame(cc).rolling(21).std(ddof=1).to_numpy()
    a=np.cumsum(div,axis=0)
    def momentum(h):return ratio(c+a-sposta(a,h),sposta(c,h))
    f=np.stack((ratio(c,o),ratio(o,sposta(c,1)),momentum(5),v21,np.broadcast_to(local[:,None],o.shape)),axis=-1)
    g=ratio(sposta(o,-1),c)
    targets={'gap':g,'mom':momentum(21)}
    for H in (5,21):
        cash=sposta(a,-1-H)-sposta(a,-1)
        targets['y'+str(H)]=ratio(sposta(o,-1-H)+cash,sposta(o,-1))
    return f,foreign,targets
def model(f,x,g,mes,check=False,H=1,diretto=False):
    n,N=g.shape;mes=np.asarray(mes,dtype=int)
    out={k:np.full((n,N),np.nan) for k in ['B','M','F','L']}
    xx=np.column_stack([x,sposta(x,1)])
    kx=x.shape[1];features=5+kx
    rows=[];verified=False
    for start,end in zip(mes,np.r_[mes[1:],n]):
        # Ultimo esito ammesso = start - 21. Campionamento inverso poi riordino.
        step=H if diretto else 1
        minimo=(100 if H==5 else 24) if diretto else 126
        stop=start-21-(H if diretto else 0)
        if stop<minimo:continue
        lo=max(0,stop-(756 if diretto else 252))
        ist=np.arange(stop-1,lo-1,-step)[::-1]
        assert ist[-1]+1+(H if diretto else 0)<=start-21 and np.all(np.diff(ist)>=step)
        lo=ist[0]
        nfit=0
        for st in range(0,N,192):
            j=slice(st,min(st+192,N))
            a=f[lo:stop:step,j];b=xx[lo:stop:step];y=g[lo:stop:step,j]
            v=np.isfinite(a).all(2)&np.isfinite(y)&np.isfinite(b).all(1)[:,None]
            num=v.sum(0);sel=np.flatnonzero(num>=minimo)
            if not len(sel):continue
            nfit+=len(sel)
            a=a[:,sel,:];y=y[:,sel];v=v[:,sel];size=num[sel][:,None]
            d=np.concatenate((a,np.broadcast_to(b[:,None],(*a.shape[:2],b.shape[1]))),2)
            center=np.sum(np.where(v[:,:,None],d,0.),0)/size
            ym=np.sum(np.where(v,y,0),0)/size[:,0]
            raw=np.where(v[:,:,None],d-center,0)
            std=np.sqrt(np.sum(raw*raw,0)/size)
            std[std<1e-12]=1.
            z=np.ascontiguousarray((raw/std).transpose(1,0,2))
            u=np.where(v,y-ym,0.).T.copy()
            lhs=z.transpose(0,2,1)@z
            rhs=z.transpose(0,2,1)@u[:,:,None]
            ii=sel+st
            fut=f[start:end,j][:,sel];fx=xx[start:end]
            fut=np.concatenate((fut,np.broadcast_to(fx[:,None],(*fut.shape[:2],fx.shape[1]))),2)
            valid=np.isfinite(fut).all(2)
            zn=(fut-center)/std
            for key,idx in [('B',np.arange(5)),('M',np.arange(6)),('F',np.arange(features)),('L',np.r_[0:5,features:features+kx])]:
                coef=np.linalg.solve(lhs[:,idx[:,None],idx]+25*np.eye(len(idx)),rhs[:,idx])[:,:,0]
                pred=np.einsum('tij,ij->ti',zn[:,:,idx],coef)+ym
                out[key][start:end,ii]=np.where(valid,pred,np.nan)
                if check and not verified:
                    a0=z[0][:,idx]
                    fit=Ridge(alpha=25.,fit_intercept=False).fit(a0,u[0])
                    np.testing.assert_allclose(fit.coef_,coef[0],rtol=1.e-7,atol=1.e-11)
                    if key=='L':verified=True
        rows.append((start,end,lo,stop-1,stop+(H if diretto else 0),nfit))
    if check:assert verified
    return out,rows
def rank(x,mask):
    return pd.DataFrame(np.where(mask,x,np.nan)).rank(axis=1).to_numpy()
def corr(a,b,mask,threshold=10):
    mask=mask&np.isfinite(a)&np.isfinite(b)
    r=rank(a,mask);u=rank(b,mask)
    n=mask.sum(1)
    r=np.where(mask,r-(n[:,None]+1)/2,0.)
    u=np.where(mask,u-(n[:,None]+1)/2,0.)
    den=np.sqrt((r*r).sum(1)*(u*u).sum(1))
    return np.divide((r*u).sum(1),den,out=np.full(len(n),np.nan),where=(den>0)&(n>=threshold))
