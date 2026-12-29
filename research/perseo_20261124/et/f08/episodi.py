"""Diagnostica descrittiva di F08 sul catalogo intero a una seduta."""
import sys
import pandas as pd,numpy as np
from pathlib import Path
assert __debug__
P,U,OUT=map(Path,sys.argv[1:4])
for m in ['TR','USA','EU']:
    with np.load(U/f'{m}_FULL_fit.npz') as z:fit=dict(z)
    with np.load(U/f'{m}_nav.npz') as z:days=z['days'];nav={k:z['lungo_FULL_c1_'+k] for k in ['H','R','A','HA','HR']}
    with np.load(P/f'Perseo_F29/frozen/corrette/{m}.npz') as raw:
        k=pd.DatetimeIndex(raw['dates']).get_indexer(days)
        close=raw['close'][k]
    if m=='TR':
        with np.load(P/'conto_TR/barre.npz') as raw:nom=raw['raw'][:,:,3]
    pred=pd.read_csv(U/f'{m}_pronostici.csv')
    v=pred[pred.gruppo=='FULL'].pivot(index='t',columns='modello',values='coppia').dropna()
    rows=[]
    for r,(t,h) in enumerate(zip(fit['t'],fit['h'])):
        if t not in v.index:continue
        f,l=fit['ends'][r:r+2]
        sc=fit['score'][f:l];ids=fit['ids'][f:l]
        pos=1+np.argsort(np.argsort(-sc,axis=0,kind='stable'),axis=0)
        pair=fit['coppie'][r]
        a=np.searchsorted(ids,pair[0]);b=np.searchsorted(ids,pair[4])
        eff=1/(fit['pesi'][r]**2).sum(1)
        row=dict(area=m,mese=str(days[h])[:7],stima=str(days[h])[:10],termine=str(days[h+21])[:10],
            apertura=str(days[h+1])[:10],fine_conto=str(days[h+22])[:10],maturati=fit['validazione'][r].sum(),scelta='RDGC'[fit['scelta'][r]],
            eff_R=eff[0],eff_A=eff[4],strumenti=len(ids),pos_R1_in_A=pos[a[0],4],pos_R2_in_A=pos[a[1],4],
            pos_A1_in_R=pos[b[0],0],pos_A2_in_R=pos[b[1],0],lordo_R=v.loc[t,'R'],lordo_A=v.loc[t,'A'],delta=v.loc[t,'A']-v.loc[t,'R'])
        for key in nav:
            y=nav[key]
            row['conto_'+key]=100*(y[h+22]/y[h+1]-1)
        for key,i in [('R',0),('A',4)]:
            p=pair[i]
            np.testing.assert_allclose(100*(close[h+21,p]/close[h,p]-1).mean(),row['lordo_'+key],atol=1.e-7)
            if m=='TR':
                q=nom[h:h+22,p]
                row['mancanti_'+key]=int((~np.isfinite(q)).sum())
                row['nominale_'+key]=100*(q[-1]/q[0]-1).mean()
        rows.append(row)
    u=pd.DataFrame(rows)
    u.to_csv(OUT/f'episodi_{m}.csv',index=False,float_format='%.10g')
    w=u.nsmallest(2,'delta')
    print(m,len(u),w.mese.to_list(),w.delta.sum()/u.delta.sum(),u.drop(w.index).delta.mean())
