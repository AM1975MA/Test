"""X7. Modello comune a dati sintetici e osservati. t è una seduta locale."""
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from pathlib import Path
import warnings
assert __debug__
ROOT=Path(__file__).resolve().parent
OUT=ROOT/'out'
PR=ROOT.parent/'private7'
OUT.mkdir(exist_ok=True); PR.mkdir(exist_ok=True)
def save(x,f):
    pd.DataFrame(x).to_csv(OUT/(f+'.csv'),index=False,float_format='%.12g')
def div(a,b):
    return np.divide(a,b,where=b>1.e-12,out=np.full(np.broadcast_shapes(a.shape,b.shape),np.nan))
def stdrank(x,w):
    r=rankdata(np.where(w,x,np.nan),axis=1,nan_policy='omit')
    c=np.where(w,r-(w.sum(1,keepdims=True)+1)*.5,0.)
    return np.where(w,div(c,np.sqrt(div((c*c).sum(1,keepdims=True),w.sum(1,keepdims=True)))),0.)
def dot(a,b,n):
    return div((a*b).sum(1),n)
def partial(xx,yy,w):
    # Invarianza delle correlazioni parziali rispetto a traslazioni e scale.
    out=np.full(len(w),np.nan)
    candidate=(w.sum(1)>=8)&np.isfinite(xx).all((1,2))&np.isfinite(yy).all(1)
    ids=np.flatnonzero(candidate)
    if not len(ids):return out
    a=xx[ids,:,:3];b=np.stack([xx[ids,:,3],yy[ids]],axis=2)
    res=b-a@(np.linalg.pinv(a)@b)
    nr=np.linalg.norm(res,axis=1)
    ok=(np.linalg.matrix_rank(a)==3)&(nr.min(1)>1.e-9)
    out[ids[ok]]=div(res[:,:,0]*res[:,:,1] @ np.ones(res.shape[1]),nr.prod(1))[ok]
    return out
def prepare(mom,vol,beta,freq,short,w,breadth,volbar,seed=7017):
    n=w.sum(1)
    x=np.stack([stdrank(i,w) for i in [mom,vol,beta,freq]],axis=2)
    ok=(n>=3)&np.isfinite(x).all((1,2))&((x[:,:,0]**2).sum(1)>0)&((x[:,:,3]**2).sum(1)>0)
    sr=stdrank(short,w);rho=dot(sr,x[:,:,0],n)
    hist=pd.Series(volbar).shift().rolling(252,min_periods=126).median().to_numpy()
    raw=np.column_stack([breadth-.5,volbar-hist,np.where(abs(rho)<1e-12,0,rho)])
    states=np.where(np.isfinite(raw),(raw>0).astype(float),np.nan)
    ok&=np.isfinite(states).all(1)
    # Pseudo-randomizzazione a seme fisso e ordine stabile dei soli nomi presenti.
    rng=np.random.default_rng(seed)
    perm=np.zeros_like(freq)
    for i in range(len(n)):
        perm[i,w[i]]=rng.permutation(x[i,w[i],3])
    return np.concatenate([x,x[:,:,3,None]*(states[:,None,:]*2-1),perm[:,:,None]],axis=2),states,ok
MODELS={'A':[0,1,2],'B':[0,1,2,3],'C':[0,1,2,3,4,5,6],'D':[0,1,2,7]}
def walk(x,eligible,target,h,n):
    # Nessun esito della data viene usato per stabilire se produrre una previsione.
    d,k,p=x.shape
    learn=eligible&np.isfinite(target).all(1)&((target**2).sum(1)>0)
    use=np.where(learn[:,None,None],x,0.)
    y=np.where(learn[:,None],target,0.)
    gram=(use.transpose(0,2,1)@use)/np.maximum(1,n[:,None,None])
    rhs=(use.transpose(0,2,1)@y[:,:,None])[:,:,0]/np.maximum(1,n[:,None])
    gram=gram.cumsum(0);rhs=rhs.cumsum(0);count=learn.cumsum()
    pred=np.full((d,k,4),np.nan);log=[]
    for t in range(0,d,21):
        stop=t-21-h-1
        if stop<0 or count[stop]<126:continue
        ix=np.arange(t,min(t+21,d));ix=ix[eligible[ix]]
        mat=np.zeros((p,4))
        for col,(name,c) in enumerate(MODELS.items()):
            v=gram[stop][np.ix_(c,c)]+np.eye(len(c))*.1*count[stop]
            mat[c,col]=np.linalg.solve(v,rhs[stop,c])
        pred[ix]=x[ix]@mat
        log.append((t,stop,count[stop],mat))
    return pred,log
def evaluate(x,w,eligible,y,h):
    n=w.sum(1);z=stdrank(y,w)
    z[~(np.isfinite(y)|~w).all(1)]=np.nan
    pred,log=walk(x,eligible,z,h,n)
    res={'partial':partial(x[:,:,:4],z,w),'direct':dot(x[:,:,3]-x[:,:,0],z,n)}
    for j,k in enumerate(MODELS):
        s=pred[:,:,j]
        res[k]=dot(stdrank(s,w),z,n)
        best=np.where(w,s,-np.inf).argmax(1)
        res['top'+k]=np.where(np.isfinite(res[k]),y[np.arange(len(y)),best],np.nan)
    r=pd.DataFrame(res)
    for a,b in ['BA','CB','CA','BD']:r[a+b]=r[a]-r[b]
    return r,pred,log
def prefix(x,w,ok,y,h,pred,end):
    yy=y[:end].copy();yy[-(h+1):]=np.nan
    z=stdrank(yy,w[:end]);z[~(np.isfinite(yy)|~w[:end]).all(1)]=np.nan
    s,_=walk(x[:end],ok[:end],z,h,w[:end].sum(1))
    np.testing.assert_allclose(s,pred[:end],atol=1.e-12,rtol=0,equal_nan=True)
    return int(np.isfinite(s[:,:,0]).any(1).sum())
