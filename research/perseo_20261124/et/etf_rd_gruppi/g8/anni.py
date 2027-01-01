"""Anni civili a parità di calendario. Fino al 2 novembre per il 2026."""
from pathlib import Path
import numpy as np,pandas as pd
p=Path('g8priv');rows=[]
for m in ['TR','USA','EU']:
    with np.load(f'sim8/{m}_mercato.npz') as e:
        mo=e['mo']
    with np.load(p/f'{m}_conto.npz') as z,np.load(p/f'{m}_orizzonti.npz') as rq:
        for sc in ['c1','c2','v1','v2','s1','s2']:
            b=z[sc+'Z'][mo];a=rq[sc+'RQ'][mo]
            for t in range(7):
                i=12*t;j=min(i+12,82);u=a[j]/a[i];v=b[j]/b[i]
                rows.append(dict(area=m,scenario=sc,anno=2020+t,mesi=j-i,Z=100*(v-1),RQ=100*(u-1),delta_pp=100*(u-v),
                                 vantaggio_finale_senza_anno_pct=100*((a[-1]/u)/(b[-1]/v)-1)))
df=pd.DataFrame(rows);df.to_csv('g8/anni_rq.csv',index=False,float_format='%.12g')
