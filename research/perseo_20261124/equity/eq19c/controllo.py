"""Ricostruzione del patrimonio giornaliero dal giornale ordini del catalogo."""
import pandas as pd,numpy as np
from pathlib import Path
C=Path('eq19c');D=Path('tmp19c')
z=np.load('tmp17/barre.npz');x=z['raw'];op=x[:,:,0]
pr=pd.DataFrame(np.where((op>0)&(z['pc']>0),op,np.nan)).ffill().fillna(1).to_numpy()
di=np.nan_to_num(x[:,:,5]);p=np.load('tmp12/prices_TR.npz');dates=pd.DatetimeIndex(p['dates']);names=p['tickers']
ix=np.load('tmp12/test_CM.npz')['ix'];m=np.load('esecuzione/C/segnali.npz')['m']
pairs=np.load(D/'pairs.npz')
trades=pd.concat([d.query("j==90 and versione=='EQ17'") for d in pd.read_csv(D/'conto_ordini.csv.gz',chunksize=100000)])
tot=pd.read_csv(C/'conto.csv.gz').query("j==90 and versione=='EQ17'").set_index(['strategia','scenario'])
allnav=pd.DataFrame(index=dates);rows=[]
for (k,s),g in trades.groupby(['strategia','scenario']):
 lag=int(s in ('ritardo','congiunto'));plan=pairs[k][-1]
 ii=g.id.to_numpy();t=g.seduta.to_numpy();qty=g.quantita.to_numpy()
 act=plan[np.searchsorted(ix,t-lag,side='right')-1]
 assert ((act[qty>0]==ii[qty>0,None]).any(1)).all()
 ids,j=np.unique(ii,return_inverse=True)
 h=np.zeros((len(dates),len(ids)));np.add.at(h,(t,j),qty);h=h.cumsum(axis=0)
 assert h.min()>=0
 cash=10000-np.bincount(t,weights=qty*pr[t,ii]+g.costo.to_numpy(),minlength=len(h)).cumsum()
 holdings=np.vstack([np.zeros((1,len(ids))),h[:-1]])
 nav=np.r_[10000,cash[:-1]]+(holdings*pr[:,ids]).sum(1)+(holdings*di[:,ids]).sum(1).cumsum()
 dd=1-nav/np.maximum.accumulate(nav);b=dd.argmax();a=nav[:b+1].argmax()
 np.testing.assert_allclose([nav[-1],dd[b]],tot.loc[(k,s),['finale','dd']].to_numpy(dtype=float),rtol=0,atol=1e-7)
 allnav[k+'_'+s]=nav
 u=np.searchsorted(ix+lag,b,side='left')-1
 who=','.join(names[ids[holdings[b]>0]])
 rows.append([k,s,dates[a],dates[b],dd[b],who,(plan[u]<1848).sum(),nav[a],nav[b]])
 if k=='CASSA':
  fill=ix+lag
  for e,goal in zip(fill,plan):
   if (goal==1848).all() and (h[e]>0).any():print('sospeso',s,dates[e])
  assert not (h[fill[(plan==1848).all(axis=1)]]>0).any()
allnav.to_csv(D/'giorni.csv',index_label='data')
res=pd.DataFrame(rows,columns='strategia scenario picco minimo dd titoli_al_minimo posti_investiti capitale_picco capitale_minimo'.split())
res.to_csv(C/'cali.csv',index=False)
print(res.to_string(index=False))
# Rendimenti nel tratto comune di massima perdita in base, assegnati al piano realmente attivo.
ix0=np.searchsorted(ix,np.arange(len(dates)-1),side='right')-1
q=pd.read_csv(C/'mesi.csv')
d=pd.DataFrame({'data':dates[:-1],'data_fine':dates[1:],'n':np.r_[-1,q.n.to_numpy()][ix0+1]})
for col in ['CASSA_base','R149_base']:
 d[col]=np.diff(np.log(allnav[col]))
 selected=res[(res.strategia==col.split('_')[0])&(res.scenario=='base')].iloc[0]
 assert selected.picco==pd.Timestamp('2024-07-11') and selected.minimo==pd.Timestamp('2025-04-07')
cut=d[(d.data>=selected.picco)&(d.data_fine<=selected.minimo)]
diag=cut.groupby('n').agg(sedute=('n','size'),log_cassa=('CASSA_base','sum'),log_locale=('R149_base','sum')).reset_index()
print(diag)
print(np.expm1(diag[['log_cassa','log_locale']]))
diag.to_csv(C/'calo_copertura.csv',index=False)
