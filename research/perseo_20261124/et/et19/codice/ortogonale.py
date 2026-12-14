from geometria import *
from scipy.special import gammaln
def sostituisci(sim,W):
    mot,v,r=sim
    win=sliding_window_view(W,21,axis=-1)
    def norma(x):
        n=np.isfinite(x).sum(-1);d=np.maximum(n-1,1)
        coeff=d*np.exp(gammaln(d/2)-gammaln((d+3)/2))/np.sqrt(np.pi)
        return coeff*np.sqrt(np.maximum(np.nansum(x*x,-1)-np.nansum(x,-1)**2/np.maximum(n,1),0))
    now=mot.copy()
    now[...,1]-=norma(win)*mot[...,5]
    drift=np.nansum(W[:,-24:-3],1)/np.maximum(np.isfinite(W[:,-24:-3]).sum(1),1)
    signs=np.array(list(product([-1,1],repeat=3)))
    tails=drift[:,None,None]+abs(W[:,-3:]-drift[:,None])[:,None,:]*signs[None,:,:]
    paths=np.concatenate([W[:,None,-3:],np.broadcast_to(drift[:,None,None],(len(W),1,3)),tails],1)
    history=np.broadcast_to(W[:,None,-23:-3],(len(W),10,20))
    final=sliding_window_view(np.concatenate([history,paths],2),21,axis=-1)
    ep=np.sign(r[:,:,-3:])*np.sqrt(abs(r[:,:,-3:]))
    last=r[:,:,-3:]-norma(final)*ep
    np.testing.assert_allclose(last[:,0],now[:,-3:,1],atol=2.e-12,equal_nan=True)
    rr=np.concatenate([np.broadcast_to(now[:,None,3:63,1],(len(W),10,60)),last],axis=2)
    return now,v,rr
def rumori(job):
    kind,seed=job;rng=np.random.default_rng(seed)
    W=rng.normal(size=(12000,86)) if kind!='t5' else rng.standard_t(5,(12000,86))*np.sqrt(.6)
    if kind=='impulso':W[:,-1]*=7
    sam=[];cross=[]
    for i in range(0,len(W),1000):
        w=W[i:i+1000];orig=simulate(w)
        for tag,z in [('R',orig),('Rstar',sostituisci(orig,w))]:
            m=z[0];de=m[:,-1,1]
            for p in (10,21,42):
                u,g,x,y=proietta(m[:,-63:,0],m[:,-63:,1],p)
                sam.append(pd.DataFrame(dict(null=kind,axis=tag,P=p,xy=y*x.conj(),xx=abs(x)**2,yy=abs(y)**2,cos=u.real,sin=u.imag,w=g)))
            for h in range(0,22):
                cross.append(pd.DataFrame(dict(null=kind,axis=tag,lag=h,e=de,v=m[:,-1-h,0],x=w[:,-1-h])))
    out=[]
    for (n,t,p),g in pd.concat(sam).groupby(['null','axis','P']):
        c=g.xy.mean()/np.sqrt(g.xx.mean()*g.yy.mean())
        out.append(dict(null=n,axis=t,P=p,n=len(g),re=c.real,im=c.imag,mod=abs(c),cos=g.cos.mean(),sin=g.sin.mean(),w=g.w.mean()))
    l=[]
    for (n,t,h),g in pd.concat(cross).groupby(['null','axis','lag']):
        l.append(dict(null=n,axis=t,lag=h,rhoV=g.e.corr(g.v),rhoRet=g.e.corr(g.x)))
    return out,l
def main():
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(max_workers=3) as pool:
        out=list(pool.map(rumori,[('iid',120),('t5',121),('impulso',122)]))
    save(pd.DataFrame([i for k in out for i in k[0]]),'controllo_sfera.csv')
    save(pd.DataFrame([i for k in out for i in k[1]]),'controllo_ritardi.csv')
    d=rose().query("h=='5'");out=[]
    for m in M:
        days,names,cl,op,vol=dati(m)
        g=d[d.market==m].copy().reset_index(drop=True);ix=days.get_indexer(g.date);j=names.get_indexer(g.ticker)
        W=take(returns(cl),ix,j)
        f=fase(sostituisci(simulate(W),W),21)
        out.append(pd.concat([g[K],pd.DataFrame(f).add_prefix('B_')],axis=1))
    save(pd.concat(out),'proiezione.csv.gz')
if __name__=='__main__':main()
