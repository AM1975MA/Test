"""Ridge prequenziale per linea, o con coefficienti comuni al mercato."""
from comune import *
MODELS=['H','B','O','T','P','C']
pairs=[('C','B'),('P','B'),('O','B'),('T','O'),('C','T')]
GROUPS=[np.arange(14),np.r_[0:14,27:35],np.r_[0:14,25:99],np.arange(25),np.arange(99)]
def features(a,k):
    curr=a['state'][k].astype(int)-1
    prev=a['prev'][k].astype(int)-1
    x=np.zeros((len(k),99))
    x[:,:27]=a['x'][k]
    x[np.arange(len(k)),27+curr]=1
    x[np.arange(len(k)),35+8*prev+curr]=1
    return x
def targets(y):
    return np.column_stack((y>0,y,np.abs(y)))
def gram(X,y):
    # Le ultime quattro colonne sono i tre bersagli e l'intercetta.
    A=np.column_stack((X,targets(y),np.ones(len(y))))
    return A.T@A
def fit(g):
    n=g[-1,-1];mean=g[-1,:-1]/n
    mat=g[:-1,:-1]/n-np.outer(mean,mean)
    var=mat.diagonal()[:99].copy()
    mat[np.diag_indices(99)]+=np.r_[np.maximum(var[:27],1.e-12),np.ones(72)]
    a=np.zeros((100,6,3))
    for k,index in enumerate(GROUPS,1):
        a[index,k]=np.linalg.solve(mat[np.ix_(index,index)],mat[index,-3:])
    a[-1]=mean[-3:]-np.einsum('j,jkl->kl',mean[:99],a[:-1])
    return a.reshape(100,18)
def predict(x,b):
    f=(x@b[:-1]+b[-1]).reshape(len(x),6,3)
    f[:,:,0]=np.clip(f[:,:,0],.01,.99)
    return f
def stima(m):
    a=carica(m);d,names,_,_=dati(m)
    month,_=calendario(d);i=a['i'];j=a['j'];mo=a['mo']
    eligible=(mo>=0)&(mo<len(MONTHS))
    ix=np.flatnonzero(eligible);np.save(OUT/f'{m}_indici.npy',ix)
    grp=np.searchsorted(j,np.arange(len(names)+1))
    cuts=np.searchsorted(month,list(Q))
    for h in HOR:
        print(m,h,'origini',len(ix))
        y=a[f'r{h}'];known=np.isfinite(y)
        total=np.zeros((len(cuts),103,103))
        pred=np.full((len(ix),6,3),np.nan,dtype='float32')
        train=np.zeros(len(ix),'i4');endtr=np.full(len(ix),-1,'i4')
        for n in range(len(names)):
            s,t=grp[n:n+2]
            if t==s:continue
            u=np.arange(s,t);x=features(a,u)
            ib=np.searchsorted(i[u],cuts-h);er=np.searchsorted(mo[u],list(Q)+[len(MONTHS)])
            g=np.zeros((103,103))
            for q,stop in enumerate(ib):
                start=ib[q-1] if q else 0
                tr=np.flatnonzero(known[s+start:s+stop])+start
                if len(tr):
                    assert i[s+tr[-1]]+h<cuts[q]
                    update=gram(x[tr],y[s+tr])
                    total[q]+=update;g+=update;last=i[s+tr[-1]]+h
                left,right=er[q:q+2]
                if right<=left:continue
                if g[-1,-1]<252:continue
                pos=np.searchsorted(ix,s+left)
                r=slice(pos,pos+right-left)
                assert ix[pos]==s+left and ix[r][-1]==s+right-1
                train[r]=int(g[-1,-1]);endtr[r]=last
                pred[r]=predict(x[left:right],fit(g))
        tot=total.cumsum(axis=0)
        pool=np.full_like(pred,np.nan)
        for q,cut in enumerate(cuts):
            idx=np.flatnonzero((mo[ix]>=3*q)&(mo[ix]<3*q+3))
            if tot[q,-1,-1]<252:continue
            assert np.sum((i+h<cut)&known)==tot[q,-1,-1]
            b=fit(tot[q]);pool[idx]=predict(features(a,ix[idx]),b)
        assert np.isfinite(pred[train>0]).all() and np.isnan(pred[train==0]).all()
        assert np.isfinite(pool).all()
        assert (endtr[train>0]<cuts[mo[ix[train>0]]//3]).all()
        np.savez(OUT/f'{m}_{h}.npz',singolo=pred,comune=pool,train=train,endtr=endtr,train_pool=tot[:,-1,-1])
        print('  fit',sum(train>0),int(tot[-1,-1,-1]))
if __name__=='__main__':
    for m in MK:stima(m)
