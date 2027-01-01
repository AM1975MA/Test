"""Frequenze per decisione, a parità di storia, senza ricalibrazione."""
import numpy as np,pandas as pd
from pathlib import Path
p=Path('g8priv');rows=[]
for m in ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:
        days=e['days']
    with np.load(p/f'{m}_FULL_eventi.npz') as a,np.load(p/f'{m}_FULL_scenari.npz') as b:
        valid=np.isfinite(b['R']);q=(a['x'][:,:3]<0).all(1)&(a['x'][:,4]==1)
        sel=(b['R']>0)&q
        assert sel.sum()==pd.read_csv('g8/orizzonti.csv').query("area==@m and modello=='RQ' and scenario=='c1'").attese.item()
        dt=days[a['h']].astype('datetime64[D]');mask=~np.isin(dt,np.array(['2022-04-04','2022-07-04'],dtype='datetime64[D]'))
        for sc in ['c1','c2','v1','v2','s1','s2']:
            y=b[sc]
            for label,take in [('tutte',valid),('senza_due',valid&mask)]:
                for decision,d in [('rinvia',sel),('esegui',~sel)]:
                    k=take&d;v=y[k]*(1 if decision=='rinvia' else -1)
                    assert np.isfinite(v).all()
                    rows.append(dict(area=m,scenario=sc,prova=label,decisione=decision,occasioni=len(v),corrette=(v>1.e-7).sum(),
                               errate=(v< -1.e-7).sum(),nulle=(abs(v)<=1.e-7).sum(),media_pb=v.mean() if len(v) else np.nan,mediana_pb=np.median(v) if len(v) else np.nan))
pd.DataFrame(rows).to_csv('g8/segnale.csv',index=False,float_format='%.10g')
