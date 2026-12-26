from pathlib import Path
import numpy as np,pandas as pd
B=Path(__file__).resolve().parent
c=pd.read_csv(B/'conti.csv').query("scenario=='base'").set_index(['area','modello'])
m=pd.read_csv(B/'mesi.csv').query("scenario=='base'")
s=pd.read_csv(B/'scelte.csv')
rng=np.random.default_rng(11026)
ix=((rng.integers(34,size=(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
rows=[];rep=[];yrs=[]
for a in ['TR','USA','EU']:
    r=m[m.area==a].pivot(index='mese',columns='modello',values='logret')
    assert list(r.index)==list(pd.period_range('2024-01','2026-10',freq='M').astype(str))
    year=c.loc[(a,'Ridge'),'anni']
    def rate(x):return 100*np.expm1(x.sum(axis=-1)/year)
    for k in r:
        v=r[k].values
        assert abs(rate(v)-c.loc[(a,k),'CAGR'])<1e-8
        yrs.append([a,k,*[100*np.expm1(x.sum()) for x in (v[:12],v[12:24],v[24:],v[17:31])],rate(np.sort(v)[:-3])])
    p=s[s.area==a].pivot(index='mese',columns='modello',values='scelta')
    p['Ridge']='R10_UNICA'
    for g in ['Esteso','Locale']:
        k=g+'_graduale';x=r[k].values
        for h in ['Ridge',g+'_rigido',g+'_libero']:
            y=r[h].values
            top=np.argsort(y-x,kind='stable')[:3]
            mask=~np.isin(np.arange(34),top)
            rows.append([a,k,h,(p[h]!=p[k]).sum(),rate(x)-rate(y),c.loc[(a,k),'DD']-c.loc[(a,h),'DD'],' '.join(r.index[top]),rate(x[mask])-rate(y[mask])])
            rep.append(rate(x[ix])-rate(y[ix]))
out=pd.DataFrame(rows,columns='area modello contro diverse deltaCAGR deltaPerdita migliori3 deltaSenza3'.split())
rep=np.stack(rep)
sigma=rep.std(axis=1,ddof=1);ok=sigma>1.e-10
q=np.quantile(np.max(np.abs(rep[ok]-out.deltaCAGR.values[ok,None])/sigma[ok,None],axis=0),.95)
out['inf']=out.deltaCAGR-sigma*q;out['sup']=out.deltaCAGR+sigma*q
out.to_csv(B/'bande.csv',index=False)
anni=pd.DataFrame(yrs,columns='area modello anno24 anno25 ott26 giugno25_luglio26 CAGRsenza3'.split())
anni.to_csv(B/'anni.csv',index=False)
print(q,out.round(3).to_string(index=False),anni.query('area=="TR"').round(3).to_string(index=False),sep='\n')
