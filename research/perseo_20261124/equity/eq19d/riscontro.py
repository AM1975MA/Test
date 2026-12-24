"""Verifica rapida dell'archivio privato da work, senza prezzi esterni."""
import pandas as pd,numpy as np
from pathlib import Path
C=Path('eq19d');D=Path('tmp19d')
z=pd.read_csv(C/'conto.csv.gz')
v=z.query("versione=='EQ17'")
q=pd.read_csv(C/'contrasti.csv')
a=pd.read_csv(C/'conto_audit.csv.gz')
assert len(a)==3640 and a.n.sum()==922621 and a.errore_saldi.max()<1e-7
h=pd.read_csv(C/'conto_mesi.csv.gz').query("versione=='EQ17'").set_index(['strategia','j','scenario'])
nav=h.iloc[:,2:].to_numpy()
assert nav.shape==(1820,83) and (nav[:,0]==10000).all()
yrs=(pd.Timestamp(h.columns[-1])-pd.Timestamp(h.columns[2])).days/365.2425
np.testing.assert_allclose((nav[:,-1]/nav[:,0])**(1/yrs)-1,v.set_index(['strategia','j','scenario']).loc[h.index].cagr,atol=1e-10)
for r in q.itertuples():
 t=v[v.scenario==r.scenario].pivot(index='j',columns='strategia',values='cagr')
 d=t.R149-t[r.contro]
 assert abs(r.differenza-(d[90] if r.perimetro=='catalogo' else d[:90].median()))<1e-10
 assert r.inf_estesa<0<r.sup_estesa
assert (q.differenza>0).groupby(q.contro).sum().to_dict()=={'PRIMO':0,'META':1}
a=pd.read_csv(D/'giorni.csv',index_col=0)
for k in a:
 u,s=k.split('_')
 r=v[(v.strategia==u)&(v.scenario==s)&(v.j==90)].iloc[0]
 assert abs((1-a[k]/a[k].cummax()).max()-r.dd)<1e-9
 assert abs(a[k].iloc[-1]-r.finale)<1e-7
w=pd.read_csv(D/'gambe.csv.gz')
assert len(w)==3487
c=w[w.j==90];p=c.r1;b=c.r2;r=(p+b)/2
np.testing.assert_allclose(c.coppia,r)
assert [len(c),sum(p<0),sum((p<0)&(b<0)),sum((p<0)&(r>0)),sum((p>0)&(r<0))]==[43,19,12,5,4]
x=pd.read_csv(C/'tratti.csv').query("tratto=='calo'")
for k,g in x.groupby('strategia'):
 y=a[k+'_base'];assert abs(g.quota_picco_comune.sum()-(y['2025-04-07']/y['2024-07-11']-1))<1e-9
 assert g.giorni.sum()==187
print('EQ19D OK')
