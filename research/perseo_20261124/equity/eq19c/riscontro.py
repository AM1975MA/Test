"""Verifica rapida del pacchetto EQ19C. Non richiede archivi dei prezzi."""
import pandas as pd,numpy as np
from pathlib import Path
C=Path('eq19c');D=Path('tmp19c')
z=pd.read_csv(C/'conto.csv.gz')
v=z.query("versione=='EQ17'")
q=pd.read_csv(C/'contrasti.csv')
a=pd.read_csv(C/'conto_audit.csv.gz')
x=pd.read_csv(D/'scelte.csv.gz')
assert len(x)==7462 and x.n.sum()==9948 and not x.cambia_dopo.any()
for row in x.itertuples():
 assert set(pd.Series([row.eq1,row.eq2]).dropna())==set([row.C1,row.C2])-{'CASSA'}
assert a.n.sum()==569044 and a.errore_saldi.max()<1e-7
h=pd.read_csv(C/'conto_mesi.csv.gz').query("versione=='EQ17'").set_index(['strategia','j','scenario'])
nav=h.iloc[:,2:].to_numpy()
assert nav.shape==(1092,83) and (nav[:,0]==10000).all()
yrs=(pd.Timestamp(h.columns[-1])-pd.Timestamp(h.columns[2])).days/365.2425
np.testing.assert_allclose((nav[:,-1]/nav[:,0])**(1/yrs)-1,v.set_index(['strategia','j','scenario']).loc[h.index].cagr,atol=1e-10)
for r in q.itertuples():
 t=v[v.scenario==r.scenario].pivot(index='j',columns='strategia',values='cagr')
 d=t.CASSA-t[r.contro]
 assert abs(r.differenza-(d[90] if r.perimetro=='catalogo' else d[:90].median()))<1e-10
 assert r.inf_estesa<0<r.sup_estesa
assert (q.differenza>0).groupby(q.contro).sum().to_dict()=={'R149':1,'U109':3}
a=pd.read_csv(D/'giorni.csv',index_col=0)
for k in a:
 u,s=k.split('_')
 r=v[(v.strategia==u)&(v.scenario==s)&(v.j==90)].iloc[0]
 assert abs((1-a[k]/a[k].cummax()).max()-r.dd)<1e-9
 assert abs(a[k].iloc[-1]-r.finale)<1e-7
out=pd.read_csv(C/'calo_copertura.csv')
assert (out.sedute.values==[23,164]).all()
np.testing.assert_allclose(-np.expm1(out[['log_cassa','log_locale']].sum()),[1-(a[k]/a[k].cummax()).min() for k in ['CASSA_base','R149_base']])
print('Esiti e controlli OK')
