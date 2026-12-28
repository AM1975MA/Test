"""F01. Confronti appaiati, rendimenti semplici mensili, osservazioni giornaliere interne ai blocchi."""
from comune import *
from scipy.special import ndtr,ndtri
from scipy.stats import rankdata
from functools import lru_cache
def pieces(V):
    lr=np.log(V/V[:,:1]);ret=V[:,1:]/V[:,:-1]-1
    return np.stack((lr[:,-1],lr.min(1),lr.max(1),(lr-np.maximum.accumulate(lr,1)).min(1),ret.sum(1),
        (np.minimum(0.,ret)**2).sum(1),np.full(len(V),ret.shape[1])),axis=-1)
def combine(x,y):
    a,b,c,d,e,f,g=np.moveaxis(x,-1,0);h,i,j,k,l,m,n=np.moveaxis(y,-1,0)
    return np.stack((a+h,np.minimum(b,a+i),np.maximum(c,a+j),np.minimum(np.minimum(d,k),a+i-c),e+l,f+m,g+n),axis=-1)
def ratios(x,yr):
    return np.stack((np.expm1(x[...,0]/yr)/np.maximum(-np.expm1(x[...,3]),1.e-12),
                     x[...,4]*np.sqrt(252)/np.sqrt(np.maximum(1.e-12,x[...,5]*x[...,6]))),axis=-1)
def sr(X):
    return X.mean(1)/np.maximum(X.std(1,ddof=1),1.e-13)
def sharpe_adjust(X,names,nom,targets):
    out=[]
    for start in [0,25]:
        A=X[:,start:]
        N=A.shape[1]
        z=(A-A.mean(1,keepdims=True))/A.std(1,keepdims=True)
        s=sr(A)
        eff=len(s)**2/np.sum((z.T@z/N)**2)
        assert eff>=1-1e-8 and eff<=len(s)+1e-8
        scale=float(s.std(ddof=1)) if len(s)>1 else 0
        def hurdle(n):
            if n<=1 or scale==0:return 0.
            n=max(2,n)
            return scale*((1-np.euler_gamma)*ndtri(1-1/n)+np.euler_gamma*ndtri(1-1/(n*np.e)))
        cuts=[0,hurdle(eff),hurdle(len(s)),hurdle(nom)]
        for label,j in [('max',s.argmax())]+[(k,v) for k,v in targets.items() if v>=0]:
            h=z[j]-.5*s[j]*(z[j]**2-1)
            var_iid=np.mean(h*h)
            # Bartlett a 5 ritardi. Stima di sensibilità, non una seconda probabilità indipendente.
            var_hac=var_iid+2*sum((1-jj/6)*np.dot(h[jj:],h[:-jj])/N for jj in range(1,6))
            ps=lambda var:ndtr((s[j]-np.array(cuts))*np.sqrt((N-1)/max(1e-15,var)))
            out.append([N,label,names[j],nom,len(s),eff,s[j]*np.sqrt(12),scale,*cuts[1:],*ps(var_iid),*ps(var_hac)])
    return out
def metrics_blocks(v,mo,parts,ids):
    # Le parti sono in ordine di calendario, ogni seduta compare una sola volta.
    block=np.stack([pieces(v[:,mo[p[0]]:mo[p[-1]+1]+1]) for p in parts])
    indexes=np.array(ids)
    p=block[indexes[:,0]]
    for col in indexes.T[1:]:p=combine(p,block[col])
    n=np.array([len(i) for i in parts]);duration=n[indexes].sum(1)
    cm=ratios(p,duration[:,None]/12).clip(-5,5)
    eco=cm[:,:,0]+.5*cm[:,:,1]
    X=v[:,mo[1:]]/v[:,mo[:-1]]-1
    masks=np.stack([np.isin(np.arange(82),np.concatenate([parts[i] for i in seq])) for seq in ids]).astype(float)
    r=masks@X.T;qq=masks@(X.T**2)
    sh=r/np.sqrt(np.maximum(1.e-22,duration[:,None]*qq-r*r))
    return sh,eco
def cv(v,mo,splits,do_cp=False):
    parts=np.array_split(np.arange(82),splits)
    ids=list(itertools.combinations(range(splits),splits//2))
    scores=metrics_blocks(v,mo,parts,ids)
    pc=None
    if do_cp:
        tt=list(itertools.combinations(range(splits),2))
        test=[np.concatenate([parts[p] for p in j]) for j in tt]
        train=[np.array([i for i in range(82) if np.min(abs(ts-i))>2]) for ts in test]
        dist=[min(mo[max(i,j)]-mo[min(i,j)+1] for i in tr for j in ts) for tr,ts in zip(train,test)]
        assert min(dist)>=26
        train_score=[]
        # I mesi di training hanno lunghezza variabile. Aggregare tutte le sedute per i soli mesi ammessi.
        X=v[:,mo[1:]]/v[:,mo[:-1]]-1
        for tr in train:
            rs=X[:,tr];rr=rs.mean(1)/rs.std(1)
            idx=np.concatenate([np.arange(mo[i],mo[i+1]) for i in tr])
            g=np.diff(np.log(v),axis=1)[:,idx]
            path=np.exp(np.c_[np.zeros(len(v)),np.cumsum(g,axis=1)])
            cm=ratios(pieces(path),len(tr)/12).clip(-5,5)
            train_score.append([rr,cm[:,0]+.5*cm[:,1]])
        pc=(np.stack(train_score,axis=1),metrics_blocks(v,mo,parts,tt),min(dist))
    return scores,pc
def pbo(a,b):
    # Rango 1 = peggiore. I pari non vengono attribuiti a un solo vincitore.
    a,b=a.round(11),b.round(11)
    winners=a==a.max(1,keepdims=True)
    wt=winners/winners.sum(1,keepdims=True)
    rank=rankdata(b,method='average',axis=1)/(b.shape[1]+1)
    mean=lambda q: float((wt*q).sum(1).mean())
    return [len(a),a.shape[1],mean(rank<.5),mean(rank==.5),mean(rank),float((winners.sum(1)>1).mean()),mean(b<0)]
@lru_cache(None)
def draws(L):
    n=82;rng=np.random.default_rng(20261228+L)
    idx=rng.integers(0,n,(4999,n))
    stay=rng.random((4999,n))>=1/L
    for j in range(1,n):idx[:,j]=np.where(stay[:,j],(idx[:,j-1]+1)%n,idx[:,j])
    weights=np.zeros_like(idx,dtype=float)
    np.add.at(weights,(np.arange(len(idx))[:,None],idx),1)
    assert np.all(weights.sum(1)==n)
    return weights/n
def test_spa(X,base,names,L):
    # Studentizzare usando la varianza stazionaria sui dati centrati. RC senza studentizzazione.
    d=X-base
    n=d.shape[1]
    mu=d.mean(1);noise=draws(L)@(d-mu[:,None]).T
    sd=noise.std(0,ddof=1)
    keep=sd>1e-12
    if not keep.any():return [0,'-',0.,1.,'-',0.,1.]
    mu=mu[keep];sd=sd[keep];noise=noise[:,keep];lab=names[keep]
    jj=np.argmax(mu);p0=(1+np.sum(noise.max(1)>=mu[jj]-1e-14))/5000 if mu[jj]>0 else 1.
    z=mu/sd
    cushion=np.where(z < -np.sqrt(2*np.log(np.log(n))),mu,0.)
    best=z.argmax()
    p=(1+np.sum(((noise+cushion)/sd).max(1)>=z[best]-1e-12))/5000 if z[best]>0 else 1.
    return [len(mu),lab[jj],mu[jj]*1e4,p0,lab[best],z[best],p]
