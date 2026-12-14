"""Confronto condizionato all'informazione lineare dei tre punti."""
from geometria import *
from preciso import direct
from stima import targets
NEW=['L','D','V','A','K','G','U']
MOD=['H','B','T']+NEW+['Z']
PAIRS=['GB','GL','GT','DL','VL','AL','KL','LB','UL']
BLOCKS=[slice(0,4),slice(4,11),slice(11,14),slice(14,19),slice(0,19)]
def regress(C,D,k=1.):
    return np.linalg.solve(C+np.eye(len(C))*k,D)
def fit(g):
    # Prodotto dei momenti grezzi. Intercetta libera.
    n=g[-1,-1];mean=g[-1,:-1]/n
    mat=g[:-1,:-1]/n-np.outer(mean,mean)
    scale=np.sqrt(np.maximum(mat.diagonal()[:36],1.e-12))
    S=mat[:36,:36]/np.outer(scale,scale)
    R=mat[:36,36:]/scale[:,None]
    coeff=np.zeros((36,len(NEW),3))
    C=S[:17,:17];D=S[:17,17:]
    b=regress(C,R[:17]);coeff[:17,:6]=b[:,None]
    coeff[:,-1]=regress(S,R)
    p=regress(C,D,1.e-8)
    # e = scala(Xnuovo) - scala(L) p. Cov(e) e Cov(e,y-L b).
    cross=D-C@p
    E=S[17:,17:]-D.T@p-p.T@cross
    F=R[17:]-p.T@R[:17]-cross.T@b
    if E.diagonal().min()<1.e-8:return None
    sd=np.sqrt(np.maximum(E.diagonal(),1.e-12))
    for k,s in enumerate(BLOCKS,1):
        ids=np.arange(19)[s];z=sd[s]
        w=regress(E[s,s]/np.outer(z,z),F[s]/z[:,None],len(z))/z[:,None]
        coeff[17+ids,k]=w
        coeff[:17,k]-=p[:,s]@w
    coef=coeff.reshape(36,-1)/scale[:,None]
    return np.vstack([coef,np.tile(mean[-3:],len(NEW))-mean[:36]@coef])
def predict(x,b):
    f=(x@b[:-1]+b[-1]).reshape(len(x),len(NEW),3)
    f[:,:,0]=np.clip(f[:,:,0],.01,.99)
    return f
def dati25(m):
    a=carica(m);ix=np.load(OUT/f'{m}_indici.npy')
    X=np.column_stack([a.pop('x')[:,:14],np.load(DEST/f'{m}_geo.npy',mmap_mode='r')])
    return a,ix,X
def pred(m,h,mode):
    with np.load(OUT/f'{m}_{h}.npz') as prev, np.load(DEST/f'{m}_{h}.npz') as now:
        return np.concatenate([prev[mode][:,[0,1,3]],now[mode]],axis=1)
def model(m):
    a,ix,X=dati25(m);d,names,_,_=dati(m)
    month,_=calendario(d);i=a['i'];j=a['j'];mo=a['mo']
    assert np.array_equal(ix,np.flatnonzero((mo>=0)&(mo<len(MONTHS))))
    grp=np.searchsorted(j,np.arange(len(names)+1))
    cuts=np.searchsorted(month,list(Q))
    exact=[]
    for h in [21,1,5,10]:
        y=a[f'r{h}'];known=np.isfinite(y)
        total=np.zeros((len(cuts),40,40))
        fo=np.full((len(ix),len(NEW),3),np.nan,dtype='float32')
        train=np.zeros(len(ix),'i4');endtr=np.full(len(ix),-1,'i4')
        for n in range(len(names)):
            s,t=grp[n:n+2]
            if t==s:continue
            ib=np.searchsorted(i[s:t],cuts-h)+s
            er=np.searchsorted(mo[s:t],list(Q)+[len(MONTHS)])+s
            g=np.zeros((40,40))
            for q,stop in enumerate(ib):
                start=ib[q-1] if q else s
                tr=np.flatnonzero(known[start:stop])+start
                if len(tr):
                    assert i[tr[-1]]+h<cuts[q]
                    Z=np.column_stack((X[tr],targets(y[tr]),np.ones(len(tr))))
                    update=Z.T@Z
                    total[q]+=update;g+=update;last=i[tr[-1]]+h
                left,right=er[q:q+2]
                if right<=left or g[-1,-1]<252:continue
                pos=np.searchsorted(ix,left)
                rg=slice(pos,pos+right-left)
                assert ix[pos]==left and ix[rg][-1]==right-1
                train[rg]=int(g[-1,-1]);endtr[rg]=last
                weights=fit(g)
                if weights is None:
                    past=np.flatnonzero(known[s:stop])+s
                    fo[rg]=direct(X[past],targets(y[past]),X[left:right])[0]
                    exact.append([m,names[n],h,q,len(past),right-left])
                else:fo[rg]=predict(X[left:right],weights)
        tot=total.cumsum(axis=0)
        pool=np.full_like(fo,np.nan)
        for q,cut in enumerate(cuts):
            idx=np.flatnonzero((mo[ix]>=3*q)&(mo[ix]<3*q+3))
            assert tot[q,-1,-1]>=252 and np.sum((i+h<cut)&known)==tot[q,-1,-1]
            pool[idx]=predict(X[ix[idx]],fit(tot[q]))
        assert np.isfinite(fo[train>0]).all() and np.isnan(fo[train==0]).all()
        assert np.isfinite(pool).all() and (endtr[train>0]<cuts[mo[ix[train>0]]//3]).all()
        with np.load(OUT/f'{m}_{h}.npz') as prev:
            for nam,v in [('train',train),('endtr',endtr),('train_pool',tot[:,-1,-1])]:
                np.testing.assert_array_equal(prev[nam],v)
        np.savez(DEST/f'{m}_{h}.npz',singolo=fo,comune=pool,train=train,endtr=endtr,train_pool=tot[:,-1,-1])
        print(m,h,'previsioni',sum(train>0),'pool',int(tot[-1,-1,-1]),flush=True)
    return exact
if __name__=='__main__':
    exact=[]
    for m in MK:exact.extend(model(m))
    salva(pd.DataFrame(exact,columns='market ticker h q train emesse'.split()),'precisione.csv')
