from base import *
from scipy.special import expit
from sklearn.linear_model import LogisticRegression
events=['ultimo','primo','sotto_mediana']
models=['comune','vol','rischio','anno','completo']
width=[1,3,6,8,10]
def features(vol,beta,anno,lungo):
    return np.column_stack([np.ones(len(vol)),vol,vol**2,beta,beta**2,beta*vol,anno,anno**2,lungo,lungo**2])
def fit(x,y,w,check=False):
    # Tre obiettivi binari separati, stessa matrice. Newton con penalità unitaria eccetto l'intercetta.
    c=np.zeros((x.shape[1],3));pen=np.eye(len(c));pen[0,0]=0
    assert np.all((y.sum(0)>0)&(y.sum(0)<len(y)))
    for _ in range(32):
        p=expit(x@c)
        gradient=x.T@((p-y)*w[:,None])+pen@c
        if abs(gradient).max()<2.e-9:break
        v=(w[:,None]*p*(1-p)).T
        h=x.T@(x[None,:,:]*v[:,:,None])+pen
        c-=np.linalg.solve(h,gradient.T[:,:,None])[:,:,0].T
    else:raise ArithmeticError('Newton')
    if check and len(c)>1:
        for i in range(y.shape[1]):
            clf=LogisticRegression(C=1.,tol=1.e-11,max_iter=500,solver='lbfgs').fit(x[:,1:],y[:,i],sample_weight=w)
            np.testing.assert_allclose(expit(x@c[:,i]),clf.predict_proba(x[:,1:])[:,1],rtol=0,atol=2.e-6)
    return c
def predict(x,y,ts,months,h,full_only=False,check=False):
    # Tutte le righe con data valida ricevono una previsione prima del filtro sugli esiti disponibili.
    n=int(ts.max()+1);good=np.isfinite(y).all(1);cnt=np.bincount(ts[good],minlength=n)
    result=np.full((len(x),1 if full_only else len(models),3),np.nan)
    log=[];verified=False
    for start,end in zip(months,np.r_[months[1:],n]):
        rows=np.arange(start-22-h,max(-1,start-22-h-756),-h)
        if not len(rows):continue
        rows=rows[cnt[rows]>0]
        if len(rows)<(42 if h==5 else 12):continue
        assert rows.max()+h+1<=start-21 and np.all(-np.diff(rows)>=h)
        span=np.zeros(n,bool);span[rows]=True
        train=np.flatnonzero(span[ts]&good);test=np.flatnonzero((ts>=start)&(ts<end))
        if not len(test):continue
        w=1/cnt[ts[train]];assert abs(w.sum()-len(rows))<1.e-6
        for i,k in enumerate([width[-1]] if full_only else width):
            c=fit(x[train,:k],y[train],w,check and not verified)
            result[test,i]=expit(x[test,:k]@c)
        verified=True
        log.append(dict(H=h,inizio=start,primo=rows.min(),ultimo=rows.max(),fine_esiti=rows.max()+h+1,
            date_stima=len(rows),separazione=start-rows.max()-h-1,righe=len(train),previsioni=len(test)))
    assert verified
    return result,log
def labels(y,v):
    lo,_,hi=code(y,v)
    mid=pd.DataFrame(np.where(v,y,np.nan)).median(1).to_numpy()
    a=np.stack([lo,hi,y<mid[:,None]],axis=2).astype(float)
    a[~v]=np.nan
    return a
