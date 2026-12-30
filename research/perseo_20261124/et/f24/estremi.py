"""Controllo descrittivo dopo gli esiti. Stesse date e stessi pesi per entrambe le code."""
import numpy as np,pandas as pd
from pathlib import Path
out=[]
for m in ('TR','USA','EU'):
    with np.load(f'sim24/{m}/previsioni.npz') as z:rows=z['righe']
    with np.load(f'sim8/{m}_mercato.npz') as z:
        op=z['op'];div=z['div'].cumsum(0);ok=z['ok'] & (op>0)&np.isfinite(op)
    dates=[]
    for h in np.unique(rows[:,0]).astype(int):
        v=rows[rows[:,0]==h];J=v[:,1].astype(int)
        a=h+1;b=a+21
        obs=ok[a,J]&ok[b,J]
        ret=(op[b,J[obs]]+div[b,J[obs]]-div[a,J[obs]])/op[a,J[obs]]-1
        high=v[:,6]>=np.quantile(v[:,6],.9)
        for name,ids in [('intero',np.ones(len(ret),bool)),('alto',high[obs]),('resto',~high[obs])]:
            r=ret[ids]
            dates.append(dict(area=m,insieme=name,h=h,n=len(r),rialzi=100*(r>=.1).mean(),
                      ribassi=100*(r<=-.1).mean(),media=100*r.mean(),ampiezza=100*np.abs(r).mean(),
                      previsione=100*v[obs,6][ids].mean()))
    d=pd.DataFrame(dates);d.to_csv(f'sim24/{m}/code.csv',index=False)
    for k,x in d.groupby('insieme'):
        out.append(dict(area=m,insieme=k,date=len(x),osservazioni=x.n.sum(),
                        **x[['rialzi','ribassi','media','ampiezza','previsione']].mean().to_dict()))
pd.DataFrame(out).to_csv('f24/risultati/estremi.csv',index=False,float_format='%.10g')
print(pd.DataFrame(out).round(3).to_string(index=False))
