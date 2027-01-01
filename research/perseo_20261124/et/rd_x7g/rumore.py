from prova import *
from model import prepare
import multiprocessing as mp
def sim(i):
    rng=np.random.default_rng(9071000+i)
    r=rng.normal(0,.01,(1510,12));c=(1+r).cumprod(0)
    s=np.sign(r).cumsum(0);t=np.arange(253,len(c)-22)
    a=c[t-21]/c[t-252]-1;f=(s[t-21]-s[t-252])/231;u=c[t]/c[t-21]-1
    vol=pd.DataFrame(r).rolling(126).std().to_numpy()[t]
    beta=pd.DataFrame(r).rolling(126).corr(pd.Series(r.mean(1))).to_numpy()[t]
    w=np.ones_like(a,bool)
    x,state,ok=prepare(a,vol,beta,f,u,w,(u>0).mean(1),np.median(vol,axis=1))
    out=[]
    for h in (5,21):
        y=c[t+h+1]/c[t+1]-1
        z,_=calc(x,w,np.ones(len(y),bool),state,y,h,i==0)
        for k in ('L','S','K'):
            ic=z['ic'+k];pnl=(z['top'+k]-z.avg).iloc[::h].dropna()
            assert len(pnl)>=8
            out.append(dict(rep=i,H=h,regola=k,IC=ic.mean(),vsF=(ic-z.F).mean(),
              vsM=(ic-z.M).mean(),ret=pnl.mean(),q=(pnl**2).mean()))
    return out
if __name__=='__main__':
    with mp.Pool(4) as pool:a=pd.DataFrame([v for rows in pool.map(sim,range(128)) for v in rows])
    assert np.isfinite(a.drop(columns='regola')).all().all()
    a.to_csv(Q/'sim.csv',index=False)
    rows=[]
    for (h,k),g in a.groupby(['H','regola']):
        assert g.rep.nunique()==len(g)==128
        g=g.copy()
        g['Sharpe']=g.ret*np.sqrt(252/h/g.q.mean())
        for name in ['IC','vsF','vsM','Sharpe']:
            v=g[name];t=v.mean()*np.sqrt(len(v))/v.std(ddof=1)
            rows.append(dict(H=h,regola=k,metrica=name,media=v.mean(),t=t,p=2*student.sf(abs(t),127)))
    d=pd.DataFrame(rows).sort_values('p')
    d['holm']=np.minimum(1,np.maximum.accumulate(d.p.to_numpy()*np.arange(len(d),0,-1)))
    save(d,'rumore');print(d.head(3))
    assert d.holm.min()>.05
    (Q/'ok').write_text('128')
