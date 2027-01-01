"""Exploratory KR11, decided after the primary read. No new parameter search."""
import pandas as pd,numpy as np
from metrics import models,areas
def ba(p,y):
    p=np.asarray(p);y=np.asarray(y)
    return np.mean([np.mean((1+s*np.sign(p[s*y>0]))/2) for s in [-1,1]]) if np.any(y>0) and np.any(y<0) else np.nan
def main():
    a=pd.read_parquet('private/previsioni.parquet').query('misura and H==21').copy()
    rows=[];summary=[]
    for m in areas:
        b=a[a.area==m].copy()
        t0=b.t.min()
        assert ((b.t-t0)%5==0).all()
        b['fase']=(b.t-t0)//5%5
        for period,d in [('intero',b),('pubblicati',b[b.data>='2025-11-14'])]:
            for model in models:
                for i,u in d.groupby('fase'):
                    assert np.diff(np.sort(u.t.unique())).min()>=25
                    rows.append(dict(area=m,periodo=period,modello=model,fase=i,n_date=u.data.nunique(),coppie=len(u),BA=ba(u[model],u.y)))
                p=d[model];y=d.y
                common=d.groupby('data')[[model,'y']].mean()
                z=d.groupby('data')[[model,'y']].transform('mean')
                s=dict(area=m,periodo=period,modello=model,date=len(common),BA=ba(p,y),BA_paniere=ba(common[model],common.y),
                       BA_solo_comune=ba(z[model],y),BA_relativa=ba(p-z[model],y-z.y),
                       sensibilita_su=((1+np.sign(p[y>0]))/2).mean(),sensibilita_giu=((1-np.sign(p[y<0]))/2).mean())
                if model!='TimesFM':
                    for k in ['a','b']:s['BA_'+k]=ba(d[model+'_'+k],y)
                summary.append(s)
    r=pd.DataFrame(rows)
    s=pd.DataFrame(summary)
    ag=r.groupby(['area','periodo','modello']).BA.agg(min_fase='min',max_fase='max',sopra50=lambda v:(v>.5).sum()).reset_index()
    v=s.merge(ag,on=['area','periodo','modello'])
    v.to_csv('out/componente.csv',index=False)
    r.to_csv('out/fasi.csv',index=False)
    print(v.query('modello=="Kronos" or (modello=="Chronos" and area=="USA")').round(5).to_string(index=False))
    print(r.query('periodo=="intero" and (modello=="Kronos" or (modello=="Chronos" and area=="USA"))').round(4).to_string(index=False))
if __name__=='__main__':main()
