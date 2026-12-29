"""Intervalli simultanei con serie di mesi appaiati, per famiglia e scenario."""
import numpy as np,pandas as pd
def bande(keys,cols,scale=1.):
    v=np.stack(cols,axis=1)*scale;bands=[]
    mask=np.flatnonzero(np.isfinite(v).any(1));v=v[mask[0]:mask[-1]+1]
    n=len(v);mm=np.isfinite(v);num=np.nan_to_num(v)
    est=np.nanmean(v,0)
    for b in (3,6,12):
        rng=np.random.default_rng(31122026)
        starts=rng.integers(n,size=(10000,(n+b-1)//b))
        ix=((starts[:,:,None]+np.arange(b))%n).reshape(len(starts),-1)[:,:n]
        f=np.zeros((10000,n));np.add.at(f,(np.arange(len(f))[:,None],ix),1.)
        assert (f.sum(1)==n).all()
        counts=f@mm.astype(float);assert counts.min()>0
        ys=f@num/counts;sd=ys.std(0,ddof=1);ok=sd>1e-10
        mx=(abs((ys[:,ok]-est[ok])/sd[ok])).max(1)
        crit=np.quantile(mx,.95,method='higher')
        for t,k in enumerate(keys):
            z=crit*sd[t] if ok[t] else np.nan
            bands.append(dict(**k,validi=mm[:,t].sum(),blocco=b,famiglia=len(keys),attivi=ok.sum(),delta=est[t],se=sd[t],critico=crit,basso=est[t]-z,alto=est[t]+z,
                           p_maxT=(1+(mx>=abs(est[t]/sd[t])).sum())/10001 if ok[t] else np.nan))
    return pd.DataFrame(bands)
