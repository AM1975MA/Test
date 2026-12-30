"""Esclusione dei bersagli lordi con una delle due aperture imputata, a stati esterni fissi."""
import numpy as np,pandas as pd
from criteri import G
from modelli import train,politica
with np.load('sim8/EU_mercato.npz') as data:e=dict(data)
mo=e['mo'];month=np.minimum(81,np.searchsorted(mo,np.arange(len(e['days'])),side='right')-1)
rows=[]
with np.load('sim19/EU_azioni.npz') as az:
    for g in G:
        for lag in (1,2):
            with np.load(f'sim19/EU_{g}_c{lag}_fit.npz') as d:
                z,x,y,fam=[d[v] for v in ('z','x','y','fam')]
            k=z[:,1].astype(int);pair=z[:,2:4].astype(int)
            full=np.isfinite(y[:,0])
            mask=np.zeros(len(k),bool)
            mask[full]=~(e['ok'][k[full,None],pair[full]]&e['ok'][k[full,None]+3,pair[full]]).all(1)
            if not mask.any():continue
            assert e['ok'][k[mask,None],pair[mask]].all()
            assert all(str(dt)[:7]=='2026-03' for dt in e['days'][k[mask]+3])
            y[mask,0]=np.nan
            fit=train(z,x,y,mo,fam)
            check=politica(e,'D',month,fit)
            r=dict(area='EU',gruppo=g,lag=lag,esclusi=mask.sum())
            for sc in ['c','s']:
                changes=0
                for period in (['lungo','breve'] if g=='FULL' else ['lungo']):
                    for v in az[f'{period}_{g}_{sc}{lag}_D']:
                        q=(*map(int,v[:4]),*v[4:9])
                        changes+=int(check(q)!=v[-1])
                r[sc+str(lag)]=changes
            rows.append(r)
df=pd.DataFrame(rows);assert df.esclusi.sum()==11
df.to_csv('f19/risultati/sensibilita_eu.csv',index=False)
print(df.fillna(0).to_string(index=False))
