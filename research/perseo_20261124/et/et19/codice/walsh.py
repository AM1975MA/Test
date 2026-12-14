from geometria import *
from scipy.linalg import hadamard
@lru_cache(None)
def gruppo(seed):
    s=hadamard(128).astype(float)[:,np.random.default_rng(seed).choice(np.arange(1,128),21,replace=False)]
    assert np.array_equal(s.T@s,128*np.eye(21)) and np.all(s[0]==1)
    return s
def orto(W,seed=1907):
    G=gruppo(seed)
    shape=W.shape[:-1];w=W.reshape(-1,21);res=np.full(len(w),np.nan)
    for ids,b in gruppi(np.isfinite(w)):
        if not b[-1] or b.sum()<17:continue
        Q,L,h=polinomio(b.tobytes(),2)
        r=-L[0].copy();r[-1]+=1;r/=np.sqrt(1-h)
        T=G[:,b]
        a=(T*r).T
        coef=T.sum(1)/128
        for start in range(0,len(ids),4096):
            ix=ids[start:start+4096]; y=w[ix][:,b]@a
            z=y*abs(y)
            res[ix]=z[:,0]-z@coef
    return res.reshape(shape)
def estendi(W,sim,seed):
    motion,v,_=sim
    drift=np.nansum(W[:,-24:-3],1)/np.maximum(np.isfinite(W[:,-24:-3]).sum(1),1)
    signs=np.array(list(product([-1,1],repeat=3)))
    tails=drift[:,None,None]+abs(W[:,-3:]-drift[:,None])[:,None,:]*signs[None,:,:]
    paths=np.concatenate([W[:,None,-3:],np.broadcast_to(drift[:,None,None],(len(W),1,3)),tails],1)
    history=np.broadcast_to(W[:,None,-23:-3],(len(W),10,20))
    final=sliding_window_view(np.concatenate([history,paths],2),21,axis=-1)
    mo=motion.copy();mo[:,:,1]=orto(sliding_window_view(W,21,axis=-1),seed)
    last=orto(final,seed)
    np.testing.assert_allclose(last[:,0],mo[:,-3:,1],rtol=1.e-10,atol=2.e-12,equal_nan=True)
    rr=np.concatenate([np.broadcast_to(mo[:,None,3:63,1],(len(W),10,60)),last],2)
    return mo,v,rr
def rumori(job):
    kind,seed=job;rng=np.random.default_rng(seed)
    W=rng.normal(size=(12000,86)) if kind!='t5' else rng.standard_t(5,(12000,86))*np.sqrt(.6)
    if kind=='impulso':W[:,-1]*=7
    sam=[]
    for i in range(0,len(W),1000):
        w=W[i:i+1000];buf=sliding_window_view(w,21,axis=-1);m=moto(buf);r=orto(buf)
        for p in (10,21,42):
            u,g,x,y=proietta(m[:,-63:,0],r[:,-63:],p)
            sam.append(pd.DataFrame(dict(null=kind,axis='Walsh',P=p,xy=y*x.conj(),xx=abs(x)**2,yy=abs(y)**2,cos=u.real,sin=u.imag,w=g)))
    out=[]
    for (n,t,p),g in pd.concat(sam).groupby(['null','axis','P']):
        c=g.xy.mean()/np.sqrt(g.xx.mean()*g.yy.mean())
        out.append(dict(null=n,axis=t,P=p,n=len(g),re=c.real,im=c.imag,mod=abs(c),cos=g.cos.mean(),sin=g.sin.mean(),w=g.w.mean()))
    return out
def main():
    from concurrent.futures import ProcessPoolExecutor
    rng=np.random.default_rng(42);errs=[]
    for seed in [1907,1908,1909]:
        G=gruppo(seed); u=rng.normal(size=(36,21))
        u[:10,1:4]=np.nan
        f=orto(u[:,None,:]*G[None,:,:],seed)
        dev=np.max(abs(f@G/128)[np.isfinite(u)]);assert dev<1.e-12
        errs.append(dict(seed=seed,n=len(u),max_abs=dev,distinct=len(np.unique(G,axis=0))))
    save(pd.DataFrame(errs),'prova_walsh.csv')
    with ProcessPoolExecutor(max_workers=3) as pool:
        out=list(pool.map(rumori,[('iid',120),('t5',121),('impulso',122)]))
    save(pd.DataFrame([i for k in out for i in k]),'controllo_walsh.csv')
    d=rose().query("h=='5'");out=[]
    for m in M:
        days,names,cl,op,vol=dati(m)
        g=d[d.market==m].copy().reset_index(drop=True);ix=days.get_indexer(g.date);j=names.get_indexer(g.ticker)
        W=take(returns(cl),ix,j);sim=simulate(W)
        z=estendi(W,sim,1907);f=fase(z,21)
        for seed in (1908,1909):f[str(seed)]=fase(estendi(W,sim,seed),21)['netta']
        for p in [10,42]:f['P'+str(p)]=fase(z,p)['netta']
        out.append(pd.concat([g[K],pd.DataFrame(f).add_prefix('C_')],axis=1))
    save(pd.concat(out),'walsh.csv.gz')
if __name__=='__main__':main()
