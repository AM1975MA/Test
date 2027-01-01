from prova import *
from model import prepare
import multiprocessing as mp
from model import partial
def alert(r,h):
    return pd.Series(r).shift(22+h).rolling(126,min_periods=63).mean().to_numpy()
def sim(i):
    rng=np.random.default_rng(9072000+i)
    r=rng.normal(0,.01,(1510,12));c=(1+r).cumprod(0)
    s=np.sign(r).cumsum(0);t=np.arange(253,len(c)-22)
    a=c[t-21]/c[t-252]-1;f=(s[t-21]-s[t-252])/231;u=c[t]/c[t-21]-1
    vol=pd.DataFrame(r).rolling(126).std().to_numpy()[t]
    beta=pd.DataFrame(r).rolling(126).corr(pd.Series(r.mean(1))).to_numpy()[t]
    w=np.ones_like(a,bool)
    x,state,ok=prepare(a,vol,beta,f,u,w,(u>0).mean(1),np.median(vol,axis=1))
    rows=[]
    for h in (5,21):
        y=c[t+h+1]/c[t+1]-1
        ic=partial(x[:,:,:4],stdrank(y,w),w)
        s=alert(ic,h)
        a=np.where(np.isfinite(s),np.where(s>0,ic,-ic),np.nan)
        rows.extend([dict(rep=i,H=h,k=k,ic=np.nanmean(r)) for k,r in [('puro',ic),('firmato',a)]])
    return rows
if __name__=='__main__':
    with mp.Pool(4) as pool:a=pd.DataFrame([v for rows in pool.map(sim,range(128)) for v in rows])
    assert np.isfinite(a.ic).all()
    a.to_csv(Q/'sim_p.csv',index=False)
    rows=[]
    for (h,k),g in a.groupby(['H','k']):
        v=g.ic;t=v.mean()*np.sqrt(len(v))/v.std(ddof=1)
        rows.append(dict(H=h,metrica=k,media=v.mean(),t=t,p=2*student.sf(abs(t),127)))
    d=pd.DataFrame(rows).sort_values('p')
    d['holm']=np.minimum(1,np.maximum.accumulate(d.p.to_numpy()*np.arange(len(d),0,-1)))
    save(d,'rumore_p');print(d)
    assert d.holm.min()>.05
    (Q/'okp').write_text('128')
