"""Riscontro a prefissi delle coppie, pesi storici M6 e sensibilità Monte Carlo."""
import numpy as np,pandas as pd
from pathlib import Path
import sys
sys.path.insert(0,'W10')
import pesi
B=Path('W16')
nomi=pd.read_csv(B/'nomi.csv')
rr=[]
for m in ['TR','USA','EU']:
 f=np.load(B/f'{m}_ris.npz')
 d=pd.DatetimeIndex(f['dates']);mo=f['mo'][48:]
 a=np.load(f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz')
 cal=pd.DatetimeIndex(a['dates']);tk=pd.Index(a['names']);off=cal.get_loc(d[0])
 c=a['close'];o=a['open']
 plans=nomi[nomi.area==m].set_index(['ramo','mese'])
 for typ in ['D','NO_CLUSTER','R']:
    r=typ=='R'
    z=np.load(B/(m+'_fit.npz' if r else 'M_'+m+'_'+typ+'.npz'))
    ix=z['I'] if r else z['ix']
    for i,k in enumerate(ix):
        if k<mo[0]:continue
        row=plans.loc[('R' if r else 'H',str(d[k].to_period('M')))]
        pair=tk.get_indexer([row.primo,row.secondo])
        assert (pair>=0).all() and pd.Timestamp(row.a)<pd.Timestamp(row.piano)<=d[k]
        if r:
            assert (z['pair'][i]==pair).all()
            continue
        p=z['plan'][0,i]
        np.testing.assert_array_equal(pair,p[:2])
        h=k+off
        l=np.log(c[:h,pair]);op=np.log(o[:h,pair])
        pesi.offset=0;pesi.l=l;pesi.mom=np.clip(op[1:]-l[:-1],-.1,.1)+np.clip(l[1:]-op[1:],-.1,.1)
        rho=pesi.corr(np.diff(l[-64:],axis=0)[None])
        w=pesi.weights(np.array([h]),np.array([[0,1]]),np.array([[0,1]]),np.array([bool(p[7])]),rho)
        np.testing.assert_allclose(w[0],p[[3,4]],atol=1e-12)
        assert z['mode'][0,k]==(rho[0]<.7)
 # 1 milione di estrazioni per controllare i limiti vicini allo zero
 rng=np.random.default_rng(116027)
 x=np.array([np.diff(np.log(f[k][mo-mo[0]])) for k in ['G','M']])
 yrs=(d[mo[-1]]-d[mo[0]]).days/365.2425
 def totals(w):return sum(np.roll(x,-i,axis=1) for i in range(w))
 u=totals(6);v=totals(4);delta=[]
 for i in range(50):
    idx=rng.integers(34,size=(20000,6))
    rates=100*np.expm1((u[:,idx[:,:5]].sum(2)+v[:,idx[:,5]])/yrs)
    delta.extend(rates[0]-rates[1])
 rr.append([m,*np.percentile(delta,[2.5,97.5]),np.mean(np.array(delta)<=0)])
 print(rr[-1])
pd.DataFrame(rr,columns='area p025 p975 quota_non_positivi'.split()).to_csv(B/'precisione.csv',index=False)
pd.concat([pd.read_csv(B/f'{m}_audit.csv') for m in ['TR','USA','EU']]).to_csv(B/'audit.csv',index=False)
