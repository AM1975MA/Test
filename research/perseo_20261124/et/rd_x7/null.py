from model import *
from scipy.stats import t as student
import multiprocessing as mp
def sim(i):
    rng=np.random.default_rng(20270107+i)
    r=rng.normal(0,.01,(1120,10));l=np.cumsum(r,axis=0);t=np.arange(253,len(l)-22)
    s=np.sign(r).cumsum(0)
    mom=l[t-21]-l[t-252];f=(s[t-21]-s[t-252])/231;short=l[t]-l[t-21]
    vol=pd.DataFrame(r).rolling(126).std().to_numpy()[t]
    beta=pd.DataFrame(r).rolling(126).corr(pd.Series(r.mean(1))).to_numpy()[t]
    w=np.ones_like(f,bool)
    x,state,ok=prepare(mom,vol,beta,f,short,w,(short>0).mean(1),np.median(vol,axis=1))
    rows=[]
    for h in (5,21):
        y=np.expm1(l[t+1+h]-l[t+1])
        a,p,_=evaluate(x,w,ok,y,h)
        assert prefix(x,w,ok,y,h,p,610)>0
        rows.append(dict(rep=i,H=h,**a[['partial','BA','CB','CA','BD']].mean().to_dict()))
    return rows
if __name__=='__main__':
    with mp.Pool(4) as pool: tab=pd.DataFrame([v for rows in pool.map(sim,range(128)) for v in rows])
    assert np.isfinite(tab).all().all()
    save(tab,'repliche_N')
    stats=[]
    for h,b in tab.groupby('H'):
        for k in ['partial','BA','CB','CA','BD']:
            v=b[k];t=v.mean()*np.sqrt(len(v))/v.std(ddof=1)
            stats.append(dict(H=h,misura=k,n=len(v),media=v.mean(),t=t,p=2*student.sf(abs(t),len(v)-1)))
    a=pd.DataFrame(stats).sort_values('p')
    a['holm']=np.minimum(1,np.maximum.accumulate(a.p.to_numpy()*np.arange(len(a),0,-1)))
    save(a,'nulla');print(a.to_string(index=False))
    assert a.holm.min()>.05
