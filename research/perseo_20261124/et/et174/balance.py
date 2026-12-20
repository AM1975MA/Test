"""ET174 F. Previsione della differenza attesa, nessun accesso a nuovi esiti."""
import pandas as pd,numpy as np
from pathlib import Path
from freeze import rd,D,K,save,many
def lock():
    z=rd(D/'forecasts.csv.gz')
    a=many('forecast')
    b=np.concatenate([np.load(x,allow_pickle=False) for x in sorted(Path('et122/out').glob('pred*.npy'))])
    assert len(b)==a.ok.sum()
    a.loc[a.ok,'lv']=b[:,0]
    z=z.merge(a[K+['lv']],on=K,how='left',validate='1:1')
    cols=rd('et130/lock/scelte.csv')
    pars=rd('et122/out/parameters.csv').set_index(['market','cut'])
    rows=rd(D/'plans.csv').set_index(['m','date'])
    estimates=[]
    for (m,dt),g in z[z.f7].groupby(['market','date']):
        t=cols[(cols.market==m)&(cols.date==dt)].set_index('layer')
        q=t.cut.unique().item()
        assert q<=dt and (t['last'].fillna('')<q).all()
        v=pars.loc[m,q];assert v['last']<q
        r=rows.loc[m,dt]
        w=g.set_index('ticker').loc[[r.fav,r.mate]]
        sd=np.exp(w.lv.to_numpy())*np.sqrt(21)
        def select(i):
            base=[.05,-.05,0.][i]
            scaled=base+v['scale'+str(i)]*sd
            if i==2:scaled=np.clip(scaled,-.05,.05)
            fixed=np.full(2,v['mu'+str(i)])
            return {'fixed':fixed,'scale':scaled,'mix':(scaled+fixed)/2}[t.loc['L05'+str(i),'selected']]
        pos,neg,cen=[select(k) for k in range(3)]
        assert np.allclose(neg,-w.S1,rtol=0,atol=1.e-14)
        sign=w.sign.to_numpy()
        info=dict(m=m,date=dt,fav=r.fav,mate=r.mate)
        for k in range(3):
            A=w['A'+str(k)].to_numpy()
            E=A*(sign*pos+(1-sign)*neg)+(1-A)*cen
            assert np.isfinite(E).all()
            info['spread'+str(k)]=E[0]-E[1]
            info['conflict'+str(k)]=int(E[1]-E[0]>.003)
        estimates.append(info)
    p=pd.DataFrame(estimates)
    assert len(p)==102 and p.groupby('m').size().eq(34).all()
    save(p,'balance_plan.csv')
    print(p.groupby('m')[['conflict0','conflict1','conflict2']].sum())
if __name__=='__main__':lock()
