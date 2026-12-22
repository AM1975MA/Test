"""Calibrazione sui soli esiti conclusi prima dell'apertura di ciascun piano."""
import os,sys
for key in ['OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS']:os.environ[key]='1'
sys.path.insert(0,'prova')
from forecast import metadata
from scipy.special import expit
import pandas as pd,numpy as np
from pathlib import Path
out=Path('priv3')

def logistic(A,Y,D,T):
    w=1/np.bincount(D)[D];w=w/w.sum()
    base=w@Y
    assert 0<base<1
    if not A.shape[1]:return np.full(len(T),base)
    mu=w@A;sd=np.sqrt(w@((A-mu)**2)).clip(1.e-7)
    def scale(u):return np.c_[np.ones(len(u)),((u-mu)/sd).clip(-6,6)]
    x=scale(A);z=scale(T)
    pen=np.r_[0,np.full(A.shape[1],.02)]
    b=np.zeros(x.shape[1]);b[0]=np.log(base/(1-base))
    for k in range(40):
        p=expit(x@b)
        grad=x.T@(w*(p-Y))+pen*b
        if np.max(abs(grad))<1e-10:break
        H=x.T@((w*p*(1-p))[:,None]*x)+np.diag(pen)
        b-=np.linalg.solve(H,grad)
    assert np.max(abs(grad))<1e-9
    return expit(z@b)

def fit(X,Y,D,T):
    j=np.abs(Y)>=.03
    z=[]
    for mask in range(8):
        cols=[i for i in range(3) if mask&(1<<i)]
        p=logistic(X[:,cols+[3]],j,D,T[:,cols+[3]])
        q=logistic(X[j][:,cols],Y[j]>0,D[j],T[:,cols])
        z.append(np.c_[p,q])
    return np.stack(z,axis=1)

def run(m):
    a=np.load('run/'+m+'20.npy',mmap_mode='r')
    msr=np.load(out/f'signal{m}.npy')
    mgr=a[:,9:12]
    fam,keep,first,f7=metadata(m,a)
    ref=np.load('priv2/'+m+'.npz');mask=ref['X']
    tests=np.flatnonzero(first&(a[:,0]>=24))
    assert np.array_equal(a[tests,2],mask[:,1]) and np.array_equal(a[tests,11],mask[:,4])
    assert np.array_equal(a[tests,0]-24,mask[:,-1])
    ids=np.flatnonzero(keep);day=a[ids,1].astype(int)
    folds=[];preds=[];logs=[]
    for j in range(24,58):
        test=tests[a[tests,0]==j];cut=int(a[test[0],1])
        assert (a[test,1]==cut).all()
        before=ids[day+19<cut]
        train=before[np.isfinite(a[before,8])]
        D=a[train,1].astype(int)
        assert np.all(a[train,0]<j) and D.max()+19<cut
        y=np.expm1(a[train,8]);yex=abs(y)>=.03
        def features(ii,signal):
            vol=a[ii,4].clip(1e-5,.2)
            return np.c_[signal[ii]/(vol[:,None]*np.sqrt(20)),np.log(vol)].clip(-10,10)
        pair=[]
        for signal in [msr,mgr]:
            X,T=features(train,signal),features(test,signal)
            z=fit(X,y,D,T)
            if j in [24,40,57]:
                # Replica con archivio di esiti fisicamente troncato.
                prefix=np.searchsorted(a[:,1],cut-19)
                yc=a[:prefix,8].copy()
                sel=np.flatnonzero(keep[:prefix]&np.isfinite(yc))
                np.testing.assert_array_equal(sel,train)
                check=fit(features(sel,signal),np.expm1(yc[sel]),a[sel,1].astype(int),T)
                np.testing.assert_array_equal(check,z)
            assert np.isfinite(z).all() and (z>=0).all() and (z<=1).all()
            pair.append(z)
        np.testing.assert_array_equal(pair[0][:,:2],pair[1][:,:2])
        preds.append(np.stack(pair,axis=1))
        logs.append([m,j,ref['dates'][j-24],cut,int(D.max()+19),len(y),int(yex.sum()),len(test),pair[0][0,0,1]])
        folds.append(train)
    pred=np.concatenate(preds)
    np.savez(out/f'pred{m}.npz',pq=pred,msr=msr[tests],mgr=mgr[tests],idx=tests,
        axes=np.load(out/f'axes{m}.npy'),keep=ids)
    pd.DataFrame(logs,columns='m j date cutoff last_exit train extreme n q0'.split()).to_csv(f's3/log{m}.csv',index=False)
    print(m,pred.shape,flush=True)
if __name__=='__main__':
    for m in ['TR','EU','USA']:run(m)
