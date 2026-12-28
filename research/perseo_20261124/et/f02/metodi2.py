"""Metodi numerici della versione F01, con lo stesso livello di aggregazione."""
from comune import *
import itertools
from scipy.special import ndtr,ndtri
from scipy.stats import rankdata
def distinct(v,names):
    d={}
    for i,x in enumerate(v):d.setdefault(hashlib.sha256(x.tobytes()).digest(),i)
    ind=list(d.values())
    return v[ind],[names[i] for i in ind],ind
def sharpe(x):
    return x.mean(-1)/np.maximum(x.std(-1,ddof=1),1.e-13)
def neff(x):
    z=x-x.mean(1,keepdims=True)
    z/=np.maximum(np.linalg.norm(z,axis=1,keepdims=True),1.e-12)
    G=z.T@z
    return max(1.,np.trace(G)**2/(G**2).sum())
def cutoff(n):
    if n<=1.+1.e-9:return 0.
    if n<2:return (n-1)*cutoff(2)
    return (1-np.euler_gamma)*ndtri(1-1/n)+np.euler_gamma*ndtri(1-1/(n*np.e))
def psr(x,orig,names,nraw):
    T=x.shape[1];r=sharpe(x)
    z=(x-x.mean(1,keepdims=True))/np.maximum(x.std(1,keepdims=True),1.e-12)
    v=1-(z**3).mean(1)*r+((z**4).mean(1)-1)*r*r/4
    se=np.sqrt(np.maximum(1.e-15,v)/(T-1))
    u=z-(z*z-1)*r[:,None]/2
    lrv=(u*u).mean(1)+sum(2*(1-k/7)*(u[:,k:]*u[:,:-k]).sum(1)/T for k in range(1,7))
    hac=np.sqrt(np.maximum(lrv,1.e-15)/(T-1))
    n=neff(x);n2=neff(x-orig);disp=r.std(ddof=1) if len(r)>1 else np.nan
    ns=[n,n2,len(x),nraw]
    h=np.array([cutoff(i) for i in ns])*disp
    chosen=sorted(set([r.argmax()]+[j for j,name in enumerate(names) if not name.startswith('grid')]))
    return [[T,names[i],bool(i==r.argmax()),nraw,len(r),n,n2,disp*np.sqrt(12),r[i]*np.sqrt(12),ndtr(r[i]/se[i]),ndtr(r[i]/hac[i]),*ndtr((r[i]-h)/se[i]),*ndtr((r[i]-h)/hac[i]),*list(h*np.sqrt(12))] for i in chosen]
def stats(y):
    log=np.log(y/y[:,:1]);ret=y[:,1:]/y[:,:-1]-1
    return np.stack((log[:,-1],log.min(1),log.max(1),(log-np.maximum.accumulate(log,1)).min(1),ret.sum(1),(np.minimum(ret,0)**2).sum(1),np.full(len(y),ret.shape[1])),0)
def combine(x,y):
    a,b,c,d,e,f,g=x;h,i,j,k,l,m,n=y
    return np.array([a+h,np.minimum(b,a+i),np.maximum(c,a+j),np.minimum(np.minimum(d,k),a+i-c),e+l,f+m,g+n])
def score(x,yrs):
    a,b,c,d,e,f,g=x
    ca=np.expm1(a/yrs)/np.maximum(-np.expm1(d),1.e-12)
    so=e*np.sqrt(252)/np.maximum(np.sqrt(f*g),1.e-12)
    return np.clip(ca,-5,5)+np.clip(so,-5,5)/2
def fold_metrics(r,mo,days,blocks,remove,segments):
    def one(mask):
        sub=np.flatnonzero(mask);assert len(sub)>0
        parts=np.split(sub,np.flatnonzero(np.diff(sub)>1)+1)
        total=0;z=None
        for part in parts:
            a,b=mo[part[0]],mo[part[-1]+1]
            assert (a,b) in segments
            z=segments[a,b] if z is None else combine(z,segments[a,b])
            total+=(days[b]-days[a]).days
        return np.stack([sharpe(r[:,sub]),score(z,total/365.2425)])
    split=np.array_split(np.arange(82),blocks);arr=[];gap=1000;short=82;future=0
    for fold in itertools.combinations(range(blocks),remove):
        test=np.zeros(82,bool);test[np.concatenate([split[i] for i in fold])]=1
        train=~test
        if remove==2:
            train=np.convolve(test.astype(int),np.ones(5,dtype=int),mode='same')==0
            x,y=np.where(train[:,None]&test[None,:])
            dist=mo[np.maximum(x,y)]-mo[np.minimum(x,y)+1]
            gap=min(gap,dist.min());assert gap>=26
            future+=int((x>y).any())
        short=min(short,int(train.sum()))
        arr.append([one(train),one(test)])
    return np.asarray(arr),short,gap if remove==2 else None,future
def pbo(d):
    train=d[:,0];test=d[:,1];n=test.shape[1]
    sel=train.max(1,keepdims=True)-train<=1.e-10
    freq=sel/sel.sum(1,keepdims=True)
    ranks=rankdata(np.round(test,10),axis=1,method='average')
    q=ranks/(n+1)
    if n<2:return [np.nan]*6
    return [np.sum(freq*(q<.5))/len(q),np.sum(freq*(q==.5))/len(q),np.sum(freq*q)/len(q),np.mean(sel.sum(1)>1),np.mean((freq*train).sum(1)),np.mean((freq*test).sum(1))]
def check():
    a=np.array([[[0.,1.],[0.,1.]],[[1.,0.],[1.,0.]]])
    assert pbo(a)[0]==0 and pbo(np.stack([a[:,0],1-a[:,1]],1))[0]==1
    assert pbo(np.ones_like(a))[1]==1 and abs(neff(np.tile(np.arange(10.),(5,1)))-1)<1.e-9
    assert abs(neff(np.eye(7))-6)<1.e-8
B=4999
def weights(n,l):
    rng=np.random.default_rng(20261228+l)
    x=rng.integers(n,size=(B,n));keep=rng.random((B,n))>1/l
    for j in range(1,n):x[:,j]=np.where(keep[:,j],(x[:,j-1]+1)%n,x[:,j])
    counts=np.bincount((x+np.arange(B)[:,None]*n).ravel(),minlength=n*B).reshape(B,n)
    np.testing.assert_equal(counts.sum(1),np.full(B,n))
    return counts/n
def lrv(y,l):
    n=y.shape[1];t=np.arange(n)
    a=1.-1./l
    k=((n-t)/n)*a**t+t/n*a**(n-t)
    k=k[abs(t[:,None]-t)]
    return ((y@k)*y).sum(1)/n
def test(R,base,limits,l,W):
    x=R-R[base]
    n=x.shape[1];mu=x.mean(1);y=x-mu[:,None]
    sd=np.sqrt(np.maximum(0.,lrv(y,l)));valid=sd>1.e-12
    z=sd/np.sqrt(n);z[~valid]=np.inf
    obs=mu/z
    shift=np.where(obs< -np.sqrt(2*np.log(np.log(n))),obs,0)
    out={}
    U=W@y.T
    for name,pool in limits.items():
        ind=np.unique(np.array(pool,dtype=int));ind=ind[valid[ind]]
        if not len(ind):
            out[name]=[0,'','',np.nan,np.nan,np.nan,np.nan,np.nan];continue
        w=ind[mu[ind].argmax()];s=ind[obs[ind].argmax()]
        white=U[:,ind].max(1);spa=(U[:,ind]/z[ind]+shift[ind]).max(1)
        def p(k,ref):return (1+np.sum(k>=ref-1.e-13))/(B+1) if ref>0 else 1.
        out[name]=[len(ind),w,s,mu[w]*1.e4,mu[s]*1.e4,obs[s],p(white,mu[w]),p(spa,obs[s])]
    return out
def checktest():
    W=weights(82,6);rng=np.random.default_rng(786)
    z=rng.normal(0,.01,82)
    D=np.array([z,z+0.01+np.sin(np.arange(82))*.001, z-.01-np.sin(np.arange(82))*.001])
    e=test(D,0,{'su':[1],'giu':[2],'due':[1,1]},6,W)
    assert e['su'][-2:]==[.0002,.0002] and e['giu'][-2:]==[1.,1.] and e['due']==e['su']
    y=D-D.mean(1,keepdims=True)
    s=(y*y).mean(1)
    for k in range(1,82):
        s+=2*((1-k/82)*(5/6)**k+k/82*(5/6)**(82-k))*(y[:,:-k]*y[:,k:]).sum(1)/82
    np.testing.assert_allclose(s,lrv(y,6),atol=1.e-13)
