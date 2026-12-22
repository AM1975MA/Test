"""EQ02 · Freno PRE, due stime mensili causali. Eseguire dalla radice di lab."""
from pathlib import Path
import os
for key in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[key] = "1"
import numpy as np
import pandas as pd
from scipy.special import softmax
from scipy.optimize import minimize

PRE=['log_sigma','alert','slope5','slope_diff','draw','volratio','market5','marketdraw']
CLASSES=['down','flat','up']
# fit e predict da Perseo ET12 code/stima08.py, revisione 2331c77327be740b2ac1b9b56fddbff63bd0e795.
def fit(x,y,w):
    # Regularized multinomial log likelihood. Centered full 3-class parametrization.
    valid=np.isfinite(x);mu=np.average(np.where(valid,x,0),weights=w,axis=0)/np.maximum(np.average(valid,weights=w,axis=0),1e-10)
    xc=np.where(valid,x-mu,0);sd=np.sqrt(np.average(xc*xc,weights=w,axis=0));sd[sd<1e-9]=1.
    X=np.column_stack([np.ones(len(x)),np.clip(xc/sd,-4,4)])
    Y=np.eye(3)[y];prior=np.average(Y,weights=w,axis=0)
    def fn(b):
        a=b.reshape(-1,3)
        p=softmax(X@a,axis=1)
        loss=-w@np.log(p[np.arange(len(y)),y])+5*np.sum(a[1:]**2)
        grad=X.T@(w[:,None]*(p-Y));grad[1:]+=10*a[1:]
        return loss,grad.ravel()
    sol=minimize(fn,np.zeros(X.shape[1]*3),method='L-BFGS-B',jac=True,options={'ftol':1.e-12,'gtol':1.e-8,'maxiter':250})
    assert sol.success or np.max(abs(sol.jac))<1e-4,sol.message
    return mu,sd,sol.x.reshape(-1,3),prior
def predict(x,mu,sd,b):
    v=np.where(np.isfinite(x),np.clip((x-mu)/sd,-4,4),0)
    return softmax(b[0]+v@b[1:],axis=-1)

def features(cl,j):
    log=np.log(cl.where(cl>0))
    def lag(x):return x.shift().to_numpy()
    def past_slope(n):
        t=np.arange(n,dtype=float);t-=t.mean()
        return lag(sum(x*log.shift(n-1-h) for h,x in enumerate(t))/(t@t))
    sig=lag(log.diff().rolling(63,min_periods=50).std(ddof=1))
    scale=np.where(sig>0,sig,np.nan)
    b5=past_slope(5)
    a=lag(log-log.rolling(63,min_periods=50).max())
    bm=cl.iloc[:,j]
    alert=((bm/bm.rolling(63,min_periods=50).max()<=.92)|(bm/bm.shift(5)<=.95)).shift(fill_value=False).to_numpy()[:,None]
    fields=[np.log(scale),alert.astype(float),b5/scale,(b5-past_slope(21))/scale,
            a/scale,lag(log.diff().rolling(10,min_periods=8).std())/scale,
            lag(log.iloc[:,j:j+1].diff(5)),a[:,j:j+1]]
    return sig,alert,[np.broadcast_to(z,sig.shape) for z in fields]

def panel(path,stock):
    with np.load(path) as q:
        d=pd.DatetimeIndex(q['dates'])
        names=q['tickers'][:-2]
        j=names.tolist().index('SPY')
        assert len(names)==(1001 if stock else 76)
        assert not stock or j==1000
        # Identica data di inizio anche se per ETF esistono alcune settimane nel 2019.
        cl=pd.DataFrame(q['close'],index=pd.DatetimeIndex(q['calendar'])).loc[d]
        sig,alert,fields=features(cl,j)
        if stock:
            np.testing.assert_array_equal(sig,q['sig'][:,:-2])
        op,lo,pc=[q[field][:,:-2] for field in ('O','L','PC')]
        seen,ls=[q[field][:,:-2] for field in ('observed','low_observed')]
        low=np.where(ls&(lo>0),np.minimum(op,lo),op)
        hit=seen&(low<=pc*.945)&(pc>0)&(sig>0)
        if stock: hit[:,j]=False
        hit[-5:]=False
        i,t=np.where(hit)
        good=seen[i+5,t] & np.isfinite(op[i+5,t])
        i=i[good];t=t[good]
        ret=op[i+5,t]/np.minimum(op[i,t],pc[i,t]*.945)-1
        y=np.select([ret<=-sig[i,t],ret>=sig[i,t]],[0,2],default=1)
        X=np.column_stack([f[i,t] for f in fields])
        assert np.isfinite(ret).all()
        ev=(i,X,y)
        return d,ev,(sig,alert,fields) if stock else None

def observations(ev,cut):
    i,X,y=ev
    n=np.searchsorted(i,cut-5)
    a=i[:n]
    dates,cnt=np.unique(a,return_counts=True)
    assert a.max()+5<cut and len(dates)>=40 and len(np.unique(y[:n]))==3
    return X[:n],y[:n],1./np.repeat(cnt,cnt),len(dates),int(a.max()+5)

def run():
    save=Path('tmp02');save.mkdir(exist_ok=True)
    out=Path('eq02/out');out.mkdir(parents=True,exist_ok=True)
    de,et,_=panel('tmp/prices_USA.npz',False)
    d,az,(sigma,alert,fields)=panel('tmpstock/q.npz',True)
    assert de.equals(d)
    ym=d.to_period('M')
    start=d.get_loc('2022-01-03')
    distances={k:np.full((len(d),sigma.shape[1]+2),.055) for k in ('B','C')}
    audit=[];params=[]
    for mo in ym[start:].unique():
        k=np.flatnonzero(ym==mo)
        cut=k[0]
        u,v,w,n,h=observations(az,cut)
        r,s,t,m,e=observations(et,cut)
        z=np.stack([f[k] for f in fields],axis=-1)
        for key in ('B','C'):
            mixed=key=='C'
            if mixed:
                # Quota identica per dominio, mantenendo la scala di regolarizzazione di B.
                a=np.vstack([np.column_stack([u,np.zeros(len(v))]),np.column_stack([r,np.ones(len(s))])])
                y=np.r_[v,s];weight=np.r_[.5*w,.5*n/m*t]
                assert np.isclose(weight[:len(v)].sum(),weight[len(v):].sum())
                xx=np.concatenate([z,np.zeros((*z.shape[:2],1))],axis=2)
            else:
                a,y,weight,xx=u,v,w,z
            assert np.isclose(weight.sum(),n)
            mu,sd,b,prior=fit(a,y,weight)
            p=predict(xx,mu,sd,b)
            score=np.where(sigma[k]>0,p[:,:,0]-p[:,:,2],np.nan)
            wide=(~alert[k])&np.isfinite(sigma[k])&~(score>=.1)
            dist=np.where(wide,np.clip(3*sigma[k],.055,.12),.055)
            distances[key][k,:-2]=dist
            latest=d[max(h,e) if mixed else h]
            assert latest<mo.to_timestamp()
            audit.append(dict(mese=str(mo),modello=key,ultimo_esito=latest.date(),
              eventi_azioni=len(v),date_azioni=n,eventi_etf=len(s) if mixed else 0,
              date_etf=m if mixed else 0,peso_azioni=.5 if mixed else 1.,
              ribasso=prior[0],stasi=prior[1],rialzo=prior[2],soglia=.10,
              quota_allargata=(dist[:,:1000]>.055).mean(),distanza_media=dist[:,:1000].mean()))
            for j,label in enumerate(['intercept']+PRE+(['etf'] if mixed else [])):
                params.append(dict(mese=str(mo),modello=key,variabile=label,
                  centro=mu[j-1] if j else 0,scala=sd[j-1] if j else 1,**dict(zip(CLASSES,b[j]))))
        if mo.month in (1,7):print('Freno',mo,len(v),len(s),flush=True)
    for name,val in distances.items():
        assert val.shape==(1718,1003) and np.isfinite(val).all() and val.min()>=.055 and val.max()<=.12
        assert val.flags.c_contiguous and val.dtype==np.float64 and (val[:start]==.055).all()
        np.save(save/f'dist_{name}.npy',val)
    pd.DataFrame(audit).to_csv(out/'freno.csv',index=False)
    pd.DataFrame(params).to_csv(out/'freno_parametri.csv',index=False)

if __name__=='__main__':run()

