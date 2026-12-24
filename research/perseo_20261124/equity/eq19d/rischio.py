"""Verifica giornaliera e scomposizione monetaria per il catalogo."""
from pathlib import Path
import numpy as np,pandas as pd
C=Path('eq19d');D=Path('tmp19d')
z=np.load('tmp17/barre.npz');x=z['raw'];op=x[:,:,0];div=np.nan_to_num(x[:,:,5])
pr=pd.DataFrame(np.where((op>0)&(z['pc']>0),op,np.nan)).ffill().fillna(1).to_numpy()
q=np.load('tmp12/prices_TR.npz');days=pd.DatetimeIndex(q['dates']);cat=pd.Index(q['tickers'][:1848])
ix=np.load('tmp12/test_CM.npz')['ix'];v=pd.read_csv('tmp19c/scelte.csv.gz').query("j==90").reset_index(drop=True)
pairs=np.load(D/'pairs.npz')
trades=pd.concat([d.query("j==90 and versione=='EQ17'") for d in pd.read_csv(D/'conto_ordini.csv.gz',chunksize=100000)])
tot=pd.read_csv(C/'conto.csv.gz').query("j==90 and versione=='EQ17'").set_index(['strategia','scenario'])
allnav=pd.DataFrame(index=days);rows=[];details=[];legs=[]
start=days.get_loc('2024-07-11');end=days.get_loc('2025-04-07')
for (k,s),g in trades.groupby(['strategia','scenario']):
 lag=int(s in ('ritardo','congiunto'));plan=pairs[k][-1]
 ii=g.id.to_numpy();t=g.seduta.to_numpy();qty=g.quantita.to_numpy()
 act=plan[np.searchsorted(ix,t-lag,side='right')-1]
 assert ((act[qty>0]==ii[qty>0,None]).any(1)).all()
 ids,j=np.unique(ii,return_inverse=True)
 h=np.zeros((len(days),len(ids)));np.add.at(h,(t,j),qty);h=h.cumsum(axis=0)
 assert h.min()>=0
 fee=np.bincount(t,weights=g.costo,minlength=len(h))
 cash=10000-np.bincount(t,weights=qty*pr[t,ii]+g.costo.to_numpy(),minlength=len(h)).cumsum()
 holdings=np.vstack([np.zeros((1,len(ids))),h[:-1]])
 nav=np.r_[10000,cash[:-1]]+(holdings*pr[:,ids]).sum(1)+(holdings*div[:,ids]).sum(1).cumsum()
 dd=1-nav/np.maximum.accumulate(nav);b=dd.argmax();a=nav[:b+1].argmax()
 np.testing.assert_allclose([nav[-1],dd[b]],tot.loc[(k,s),['finale','dd']].to_numpy(dtype=float),rtol=0,atol=1e-7)
 allnav[k+'_'+s]=nav
 gain=h[:-1]*(np.diff(pr[:,ids],axis=0)+div[1:,ids])
 np.testing.assert_allclose(gain.sum(1)-fee[:-1],np.diff(nav),atol=1e-7)
 exp=(h*pr[:,ids])/nav[:,None]
 active=np.searchsorted(ix+lag,np.arange(len(gain)),side='right')-1
 complete=(active>=0)&(v.n.values[active]==2)
 rows.append([k,s,days[a],days[b],dd[b],nav[end]/nav[start]-1,exp[:-1].sum(1).mean(),exp[:-1][complete].sum(1).mean(),np.mean((h[:-1][complete]>0).sum(1)==2),np.std(np.diff(nav)/nav[:-1],ddof=1)*np.sqrt(252)])
 if k=='R149':
  for t0 in np.where(complete)[0]:
   w=v.iloc[active[t0]]
   p1,p2=cat.get_indexer([w.eq1,w.eq2]);n1=ids==p1;n2=ids==p2
   extra=~(n1|n2)
   details.append([s,days[t0],w.mese,w.usa1,w.usa2,w.eq1,w.eq2,exp[t0,n1].sum(),exp[t0,n2].sum(),gain[t0,n1].sum(),gain[t0,n2].sum(),gain[t0,extra].sum(),fee[t0],start<=t0<end])
  for t0 in range(start,end):
   w=v.iloc[active[t0]]
   legs.append([s,days[t0],w.mese,w.n,sorted([w.usa1,w.usa2])==['SMH','SOXX'],gain[t0].sum(),fee[t0],(nav[t0+1]-nav[t0])/nav[start]])
allnav.to_csv(D/'giorni.csv',index_label='data')
res=pd.DataFrame(rows,columns='strategia scenario picco minimo dd tratto_24_25 esposto esposto_complete due_posizioni_complete vol_annua'.split())
res.to_csv(C/'rischio.csv',index=False)
print(res.round(5).to_string(index=False))
d=pd.DataFrame(details,columns='scenario giorno mese usa1 usa2 eq1 eq2 peso1 peso2 pnl1 pnl2 altri costi calo'.split())
d.to_csv(D/'attribuzione.csv.gz',index=False,compression={'method':'gzip','mtime':0})
a=d.query("scenario=='base'")
print(a[['peso1','peso2']].mean(),a.groupby('mese')[['peso1','peso2']].max().eq(0).sum())
print(a.groupby('calo')[['pnl1','pnl2','altri','costi']].sum())
q=pd.DataFrame(legs,columns='scenario giorno mese n chip pnl costi frazione_picco'.split())
q.groupby(['scenario','mese','n','chip']).agg(sedute=('giorno','size'),lordo=('pnl','sum'),costi=('costi','sum'),quota_picco=('frazione_picco','sum')).to_csv(C/'episodio.csv')
print(q.query("scenario=='base'").groupby(['n','chip']).agg(sedute=('giorno','size'),lordo=('pnl','sum'),costi=('costi','sum'),quota_picco=('frazione_picco','sum')))
for s,g in q.groupby('scenario'):
 assert np.isclose(g.frazione_picco.sum(),res.query("strategia=='R149' and scenario==@s").tratto_24_25.iloc[0])
b=a[a.calo & a.usa1.isin(['SMH','SOXX'])&a.usa2.isin(['SMH','SOXX'])]
print(b[['pnl1','pnl2','altri','costi']].sum())
print(a.groupby(['mese','usa1','usa2']).agg(w1=('peso1','mean'),w2=('peso2','mean'),p1=('pnl1','sum'),p2=('pnl2','sum')).round(3).tail(17))
print('giorni oltre volume',trades.query("scenario=='base' and strategia=='R149' and quantita>volume")[['data','isin','quantita','volume']])
