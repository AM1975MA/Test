"""Verifica indipendente delle statistiche usando direttamente la fonte D2 e l'ordine ET182."""
import sys
import numpy as np
import pandas as pd
sys.path.insert(0,'et182')
from select182 import carica,ranks,metadata
raw=carica('TR')
days=pd.DatetimeIndex(raw['dates'])
nm=pd.Index(raw['names'])
fam=pd.factorize(metadata('TR').loc[nm].family)[0]
ords=ranks('TR',fam,nm)
U=np.load('tmp197/universi.npz')
K=U['mask']
a=pd.read_csv('tmp197/signal_mesi.csv').set_index(['data','filtro'])
ok=0
for j,d in enumerate(pd.DatetimeIndex(U['dates'])):
    k=days.get_loc(d)
    r=ords[str(d.date())[:7]]
    ret=raw['open'][k+20]/raw['open'][k]-1
    for z in [0,1,2,3,17,93]:
        row=a.loc[(str(d.date()),U['labels'][z])]
        assert row.esito==str(days[k+20].date())
        g=pd.DataFrame({'family':fam[r],'ret':ret[r],'score':-np.arange(len(r)),'y':K[z,j,r]})
        g=g[g.y].drop_duplicates('family')
        assert len(g)==row.famiglie
        assert abs(g.head(10).ret.mean()-g.ret.median()-row.extra10)<1e-10
        assert abs(g.ret.corr(g.score,method='spearman')-row.IC)<1e-10
        if z==0: top=set(g.dropna().nlargest(int(np.ceil(g.ret.count()*.1)),'ret').family)
        assert len(top-set(g.family))==row.perse_decile
        ok+=1
print('Graduatorie verificate',ok)
b=a.reset_index().pivot(index='data',columns='filtro',values='primi10_validi')
c=a.reset_index().pivot(index='data',columns='filtro',values='extra10')
s=b[['A','D']].eq(10).all(axis=1)
print('Mesi completi per entrambi',s.sum(),c.loc[s,['A','D']].mean())
