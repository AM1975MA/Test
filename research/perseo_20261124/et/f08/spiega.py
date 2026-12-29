"""Contributi al divario di punteggio fra coppie scelte da A e da R."""
import sys
import numpy as np,pandas as pd
from pathlib import Path
from apprendi import feature,allarga,on_reference
P,U,OUT=map(Path,sys.argv[1:4])
labels='r5 r21 r63 r126 vol21 vol126 distanza_massimo63 rischio_negativo frequenza_positivi63'.split()
rows=[]
for m in ['TR','USA','EU']:
    with np.load(U/f'{m}_FULL_fit.npz') as z:fit=dict(z)
    with np.load(U/f'{m}_mercato.npz') as z:day=z['days']
    with np.load(P/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        k=pd.DatetimeIndex(raw['dates']).get_indexer(day)
        log=np.log(raw['close'])
    for j,h in enumerate(fit['h']):
        w=log[k[h]-127:k[h]]
        dense,ext,raw,quality=allarga(w,feature(w))
        f,l=fit['ends'][j:j+2]
        ids=fit['ids'][f:l];assert np.array_equal(ids,np.flatnonzero(ext))
        x=on_reference(raw[ids],dense[ids])*quality[ids,None]
        r,a=(np.searchsorted(ids,fit['coppie'][j,i]) for i in [0,4])
        delta=x[a].mean(0)-x[r].mean(0)
        dr=delta*fit['coef'][j,0];da=delta*fit['coef'][j,4]
        for i,v in [(0,dr),(4,da)]:
            s=fit['score'][f:l,i]
            assert abs(v.sum()-(s[a].mean()-s[r].mean()))<1e-10
        assert dr.sum()<1.e-10 and da.sum()>-1.e-10
        rows.append(dict(area=m,data=str(day[h])[:10],scelta='RDGC'[fit['scelta'][j]],vantaggio_A_in_R=dr.sum(),vantaggio_A_in_A=da.sum(),
              **dict(zip(labels,da-dr))))
pd.DataFrame(rows).to_csv(OUT/'contributi.csv',index=False,float_format='%.11g')
