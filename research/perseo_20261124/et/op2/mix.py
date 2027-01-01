import ctypes as ct,numpy as np
from pathlib import Path
C=ct.CDLL(str(Path(__file__).with_name('em.so').resolve()))
arr=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')
C.fit.argtypes=[ct.c_int]*4+[arr]*3;C.fit.restype=ct.c_double
def mixture(x,limit,weight=None,shared=False):
    x=np.ascontiguousarray(x,dtype=float);n,d=x.shape
    w=np.ones(n) if weight is None else np.ascontiguousarray(weight,dtype=float)
    assert np.isfinite(x).all() and (w>0).all()
    scores=[];best=np.inf
    for k in range(1,limit+1):
        a=np.zeros(2*k*d+k)
        ll=C.fit(n,d,k,int(shared),x,w,a)
        bic=-2*ll+(k*d+(1 if shared else k*d)+k-1)*np.log(w.sum())
        scores.append(bic)
        if bic<best:
            best=bic;params=(a[:k*d].reshape(k,d),a[k*d:2*k*d].reshape(k,d),a[2*k*d:])
    return params,scores
def normed(x,mu,var,p):
    score=np.log(p)[None,:]-.5*(np.log(var)[None,:,:]+(x[:,None,:]-mu[None,:,:])**2/var[None,:,:]).sum(2)
    a=np.exp(score-score.max(1,keepdims=True));return a/a.sum(1,keepdims=True)
def nmax(n):
    return int(np.floor(np.cbrt(n)+1e-9))
def reg(wk,hx):
    # La chiusura corrente serve soltanto per assegnare lo stato.
    center=wk.mean(0);sd=np.maximum(wk.std(0),1e-12)
    z=(wk-center)/sd
    _,eig=np.linalg.eigh(z.T@z/len(z));eig=eig[:,::-1]
    # fissare il verso delle componenti
    eig*=np.sign(eig[np.abs(eig).argmax(0),np.arange(eig.shape[1])])
    x=z@eig
    trans=(hx-center)/sd@eig
    par,bic=mixture(x,nmax(len(wk)))
    centers=par[0]@eig.T*sd+center
    order=np.argsort(centers[:,0]);post=normed(trans,*par)[:,order];wp=normed(x,*par)[:,order]
    groups=wp.argmax(1);state=post[-1].argmax()
    # durata osservata in settimane e persistenza delle assegnazioni nella stima corrente
    dur=len(groups)/(1+(np.diff(groups)!=0).sum())
    return post,centers[order],bic,dur,(np.diff(groups)==0).mean()
def hurdle(raw,n):
    x=raw[raw>0]
    if len(x)<2 or np.std(x)<1.e-10:return np.nan,1,[0.],[]
    z=(x-x.mean())/x.std()
    # Compressione deterministica della distribuzione su griglia. Nessuna griglia di rendimento da ottimizzare.
    if len(z)>512:
        m=np.floor((z-z.min())/(z.max()-z.min())*511).astype(int)
        w=np.bincount(m);z=np.bincount(m,weights=z)[w>0]/w[w>0];w=w[w>0]
    else:w=None
    (mu,v,p),bic=mixture(z[:,None],nmax(n),w,True)
    k=len(p);mu=mu[:,0];ix=np.argsort(mu);a=ix[-1]
    if k==1:return np.nan,k,bic,[]
    d=mu[a]-mu[ix[:-1]]
    if np.min(d)<=1.e-9:return np.nan,k,bic,[]
    lim=((mu[a]+mu[ix[:-1]])*.5+v[a,0]*np.log(p[ix[:-1]]/p[a])/d).max()
    cut=lim*x.std()+x.mean()
    if cut<=0 or cut>=x.max():cut=np.nan
    return cut,k,bic,[mu[ix]*x.std()+x.mean(),p[ix],v[a,0]*x.var()]
