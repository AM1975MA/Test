"""One model per market, all pair-by-date predictions determined by the stored slopes."""
from common import *
import ctypes
from scipy.stats import rankdata
joint=ctypes.CDLL('./joint.so').joint
ptr=np.ctypeslib.ndpointer(np.float64,flags='C_CONTIGUOUS')
joint.argtypes=[ctypes.c_int,ptr,ptr];joint.restype=None
def features(a,cut):
    # Caller passes a physically truncated block of at most 64 closes
    assert len(cut)==64
    d=np.log(cut[1:]/cut[:-1]);r=d[-21:]
    k=np.flatnonzero(np.isfinite(cut[[0,-22,-1]]).all(0)&(np.isfinite(r).sum(0)>=19)&(np.isfinite(d).sum(0)>=55))
    n=len(k);assert n>=2
    v=r[:,k]
    z=np.column_stack([np.log(cut[-1,k]/cut[-22,k]),np.log(cut[-1,k]/cut[0,k]),
                   np.nanstd(v,axis=0,ddof=1),np.nanmean(np.sign(v),axis=0)])
    i,j=np.triu_indices(n,1);i=i.astype(np.int32);j=j.astype(np.int32)
    X=np.zeros((len(i),6))
    for h in range(4):X[:,h]=z[i,h]-z[j,h]
    joint(n,np.ascontiguousarray(v.T),X)
    assert np.isfinite(X).all()
    return SimpleNamespace(n=n,k=k,i=i,j=j,X=X,names=a.n[k],fam=a.f[k],z=z)
def key(g,a,b):
    if a not in g.names or b not in g.names:return None
    i,j=np.where(g.names==a)[0][0],np.where(g.names==b)[0][0]
    sign=1 if i<j else -1
    if sign<0:i,j=j,i
    ix=i*(2*g.n-1-i)//2+j-i-1
    assert g.i[ix]==i and g.j[ix]==j
    return ix,sign
def compress(g,y):
    # Sufficient statistics with total weight one per month
    Y=(np.sign(y[g.i]-y[g.j]))*.5
    o=np.isfinite(Y)
    if g.n<30 or np.isfinite(y).mean()<.9:return None
    x=g.X if o.all() else g.X[o]
    return np.column_stack([x.T@x,x.T@Y[o]])/len(x)
def beta(ms,d):
    A=ms[...,:d,:d];b=ms[...,:d,6]
    mag=np.diagonal(A,axis1=-2,axis2=-1)
    assert (mag>0).all()
    return np.linalg.solve(A+.25*mag[...,None]*np.eye(d),b[...,None])[...,0]
def wins(g,v):
    return (np.bincount(g.i,weights=v,minlength=g.n)-np.bincount(g.j,weights=v,minlength=g.n))/(g.n-1)
def top(g,w,limit=3):
    fam=set();res=[]
    for j in np.lexsort((g.names,-w)):
        if g.fam[j] not in fam:
            res.append(j);fam.add(g.fam[j])
            if len(res)==limit:return np.array(res)
    raise RuntimeError('insufficient distinct families')
def reselect(g,b,ms,t):
    # Analytic row mean is linear in coefficients before clipping.
    A=np.column_stack([wins(g,g.X[:,j]) for j in range(6)])
    base=A@b
    h,l,r=top(g,base)
    ix,sign=key(g,g.names[l],g.names[r])
    gap=g.X[ix]*sign
    rng=np.random.default_rng(20261216+t)
    n=len(ms)
    draw=(rng.integers(n,size=(500,(n+5)//6,1))+np.arange(6))%n
    bs=beta(ms[draw.reshape(500,-1)[:,:n]].mean(axis=1),6)
    boot=A@bs.T
    chosen=np.array([top(g,v,2) for v in boot.T])
    p=np.clip(.5+bs@gap,0,1)
    return dict(first=g.names[h],second=g.names[l],third=g.names[r],prob=np.clip(.5+gap@b,0,1),
                sd=p.std(ddof=1),confirmation=(g.fam[chosen]==g.fam[l]).any(axis=1).mean(),
                same_pair=(np.sort(g.names[chosen],axis=1)==np.sort(g.names[[h,l]])).all(1).mean(),
                spread_vol=np.nan),l,r
def local(hist,x,d):
    if len(hist)<12 or not np.isfinite(x[:d]).all():return np.nan
    rows=np.asarray(hist)
    z=rows[:,:d]; y=rows[:,-1];mu=z.mean(0);sd=z.std(0)
    sd[sd<1e-12]=1
    Z=(z-mu)/sd
    b=np.linalg.solve(Z.T@Z/len(y)+.25*np.eye(d), Z.T@(y-y.mean())/len(y))
    return np.clip(y.mean()+((np.asarray(x[:d])-mu)/sd)@b,0,1)
def gethit(v,w):
    return .5+.5*np.sign(v)*np.sign(w)
def past(a,g,y,p,now):
    if g.n<30 or np.isfinite(y).mean()<.9:return (np.nan,np.nan,0)
    r=key(g,p.fav,p.other)
    if r is None:return (np.nan,np.nan,0)
    ix,_=r
    own=gethit(g.X[ix,5],y[g.i[ix]]-y[g.j[ix]])
    exclude=a.f[np.isin(a.n,[p.fav,p.other,now.fav,now.other])]
    keep=np.isfinite(y)&~np.isin(g.fam,exclude)
    mask=keep[g.i]&keep[g.j]
    if not mask.any():return (own,np.nan,0)
    i,j=g.i[mask],g.j[mask]
    e=np.sign(y[i]-y[j])
    aux=.5*np.mean((np.sign(g.X[mask,5])-np.sign(g.X[mask,0]))*e)
    return own,aux,len(e)
def probs(g,b):
    return np.clip(.5+g.X[:,:len(b)]@b,0,1)
def selected_return(a,p,names):
    j=pd.Index(a.n).get_indexer(names);assert j.min()>=0
    return returns(a,j,a.d.get_loc(p.date),a.d.get_loc(p.end))
def pair_y(a,p,d):
    if 'second' not in d:return np.nan
    y=selected_return(a,p,[d['second'],d['third']])
    return .5+.5*np.sign(y[0]-y[1])
def predict(m):
    a=data(m)
    rows=[];ranks=[];stats=[];used=[];h3=[];h4=[];pending={}
    for t,p in enumerate(a.p.itertuples()):
        u=a.d.get_loc(p.date);cut=a.c[u-64:u].copy()
        g=features(a,cut)
        if t in [24,48,81]:
            z=features(a,a.c[:u][-64:])
            np.testing.assert_array_equal(z.X,g.X);del z
            for idx in [0,len(g.i)//2,len(g.i)-1]:
                v=np.log(cut[-21:,g.k[[g.i[idx],g.j[idx]]]]/cut[-22:-1,g.k[[g.i[idx],g.j[idx]]]])
                diff=v[:,0]-v[:,1]
                np.testing.assert_allclose(g.X[idx,4:], [g.X[idx,0]/max(.001,np.nanstd(diff,ddof=1)),np.nanmean(np.sign(diff))],atol=1e-10)
        lag,aux,naux=np.nan,np.nan,0
        if t>=2:
            old,q,d=pending.pop(t-2)
            assert pd.Timestamp(q.end)<MONTH[t].start_time
            y=returns(a,old.k,a.d.get_loc(q.date),a.d.get_loc(q.end))
            st=compress(old,y)
            if st is not None:stats.append(st);used.append(t-2)
            lag,aux,naux=past(a,old,y,q,p)
            for vec,response,h in [(d['x3'],lag,h3),(d['x4'],pair_y(a,q,d),h4)]:
                if st is not None and np.isfinite([*vec,response]).all():h.append([*vec,response])
            del old
        ev=key(g,p.fav,p.other)
        freq=np.nan if ev is None else g.X[ev[0],5]*ev[1]
        x3=[lag,abs(freq),aux];x4=[np.nan]*4
        f=dict(market=m,month=p.month,entry=p.date,cutoff=p.cutoff,exit=p.end,eligible=g.n,pairs=len(g.i),
               nfit=len(used),last=a.p.iloc[used[-1]].end if used else '',fav=p.fav,other=p.other,
               freq=freq,mature_hit=lag,aux=aux,naux=naux,nfit3=len(h3),nfit4=len(h4),
               hist3=np.mean([v[-1] for v in h3]) if len(h3)>=12 else np.nan)
        if g.n>=30 and np.isfinite(x3).all():
            f.update(p30=local(h3,x3,2),p31=local(h3,x3,3))
        if g.n>=30 and len(stats)>=12:
            ms=np.stack(stats)
            df=pd.DataFrame(dict(j=g.k))
            for method,d in [('base',5),('rel',6)]:
                b=beta(ms.mean(0),d)
                f.update({method+str(i):w for i,w in enumerate(b)})
                prob=probs(g,b)
                f[method+'_hash']=sha(prob)
                w=.5+wins(g,prob-.5)
                df[method]=w
                first,second=top(g,w,2)
                f.update({method+'_a':g.names[first],method+'_b':g.names[second],method+'_fav':np.nan if ev is None else .5+ev[1]*(prob[ev[0]]-.5)})
                if method=='rel':
                    z,l,r=reselect(g,b,ms,t)
                    z['spread_vol']=np.nanstd(np.diff(np.log(cut[-22:,g.k[l]]))-np.diff(np.log(cut[-22:,g.k[r]])),ddof=1)
                    x4=[z[k] for k in ['prob','spread_vol','sd','confirmation']]
                    f.update(z)
                    f.update(p40=local(h4,x4,2),p41=local(h4,x4,3),p42=local(h4,x4,4))
            ranks.append(df.assign(month=p.month))
        rows.append(f)
        pending[t]=(g,p,dict(f,x3=x3,x4=x4))
    if m=='TR':
        v=pd.concat(ranks)
        for k,idx in enumerate(np.array_split(np.arange(len(v)),4)):
            save(v.iloc[idx],f'ranks_TR_{k}.csv.gz')
    else:save(pd.concat(ranks),'ranks_'+m+'.csv.gz')
    save(rows,'pred_'+m+'.csv')
if __name__=='__main__':
    import sys
    check()
    predict(sys.argv[1])
