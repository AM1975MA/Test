"""Exploratory only, 21-session basket. Resample whole dates, no fitted coefficients."""
from metrics import models,areas
import numpy as np,pandas as pd
def main():
    a=pd.read_parquet('private/previsioni.parquet').query("misura and H==21").copy()
    a['inv']=1-(1+np.load('private/features.npz')['r'][a.id,-21:].astype(float)).prod(1)
    rows=[]
    for j,m in enumerate(areas):
        d=a[a.area==m].groupby('data')[['y','inv']+models].mean()
        n=len(d);y=d.y.to_numpy()
        for block in (5,10):
            g=np.random.default_rng(20270112+j*20+block)
            i=(g.integers(0,n,(9999,(n+block-1)//block,1))+np.arange(block))%n
            i=i.reshape(9999,-1)[:,:n]
            w=np.zeros((10000,n));w[0]=1
            np.add.at(w,(np.arange(1,10000)[:,None],i),1.)
            def ba(x):
                z=np.sign(x.to_numpy())
                pos=(y>0);neg=(y<0)
                denp=w@pos;denn=w@neg
                return 0.5*((w@(pos*(1+z)*.5))/np.maximum(denp,1)+(w@(neg*(1-z)*.5))/np.maximum(denn,1))
            assert (w@(y>0)).min()>0 and (w@(y<0)).min()>0
            ref=ba(d.inv)
            for mod in models:
                v=ba(d[mod])
                for name,r in [('50%',v-.5),('inversione21',v-ref)]:
                    e=r[1:]-r[0]
                    ci=np.quantile(e,[.025,.975])
                    # Bonferroni across the 18 pre-selected basket contrasts for each block length.
                    bound=np.quantile(abs(e),1-.05/18,method='higher')
                    rows.append(dict(area=m,modello=mod,blocco=block,confronto=name,BA=v[0],BA_inv=ref[0],n=n,su=(y>0).sum(),giu=(y<0).sum(),delta=r[0],
                        low=r[0]-ci[1],high=r[0]-ci[0],low18=r[0]-bound,high18=r[0]+bound,
                        corr_inversione=d[mod].corr(d.inv,method='spearman')))
    t=pd.DataFrame(rows);t.to_csv('out/paniere.csv',index=False)
    print(t.query('modello=="Kronos" or (modello=="Chronos" and area=="USA")').round(5).to_string(index=False))
    print(t.query('low18>0').shape)
if __name__=='__main__':main()
