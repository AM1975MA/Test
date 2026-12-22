"""EQ01. Prospetti a date appaiate. Stesso calendario per tutti i conti."""
from passivi import T,OUT,d,m,anni,np,pd

def run():
    t=dict(np.load(T/'conti.npz'))
    b=t['nav'][:,:,:,m]
    assert b.shape==(21,4,4,35)
    r=np.diff(np.log(b),axis=-1)
    g=np.expm1(r.sum(-1)/anni)
    assert np.allclose(g.ravel(),pd.read_csv(OUT/'conti.csv').cagr.to_numpy())
    rows=[];ris=[];checks=[]
    for s,sc in enumerate(t['scenari']):
        for a,k in enumerate(t['nomi']):
            for u,dt in enumerate(d[m[1:]]):
                rows.append(dict(scenario=sc,strategia=k,fine=str(dt.date()),rendimento=np.expm1(r[0,a,s,u])))
            diff=g[1:,a,s]-g[1:,0,s]
            x=r[0,a,s]-r[0,0,s]
            best=x.argsort()[-3:]
            keep=np.ones(len(x),bool);keep[best]=False
            delta=np.expm1(r[0,a,s,keep].sum()*34/31/anni)-np.expm1(r[0,0,s,keep].sum()*34/31/anni)
            ris.append(dict(scenario=sc,strategia=k,CAGR=g[0,a,s],delta=g[0,a,s]-g[0,0,s],mediana_800=np.median(g[1:,a,s]),mediana_delta=np.median(diff),meglio=int((diff>1e-12).sum()),peggio=int((diff< -1e-12).sum()),delta_senza3=delta,mesi_esclusi=' '.join(str(d[m[t+1]].date()) for t in best) if a else ''))
    for block in (3,6,12):
        rng=np.random.default_rng(206001+block)
        idx=((rng.integers(0,34,size=(12000,(34+block-1)//block,1))+np.arange(block))%34).reshape(12000,-1)[:,:34]
        count=np.array([(idx==i).sum(axis=1) for i in range(34)])
        assert np.all(count.sum(0)==34)
        for s,sc in enumerate(t['scenari']):
            sim=np.expm1(r[0,:,s,:]@count/anni)
            for a,k in enumerate(t['nomi'][1:],1):
                diff=sim[a]-sim[0]
                low,mid,high=np.quantile(diff,[.025,.5,.975])
                checks.append(dict(scenario=sc,strategia=k,blocco=block,p025=low,mediana=mid,p975=high,quota_positiva=np.mean(diff>1e-12)))
    pd.DataFrame(checks).to_csv(OUT/'ricampionamento.csv',index=False)
    pd.DataFrame(rows).to_csv(OUT/'mensili.csv',index=False)
    pd.DataFrame(ris).to_csv(OUT/'robustezza.csv',index=False)
    print('Completate',len(ris),'combinazioni e',len(checks),'confronti ricampionati')
if __name__=='__main__':run()
