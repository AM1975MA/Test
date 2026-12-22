"""Genera lista e movimenti B a partire dagli storici disponibili prima dell'apertura settimanale."""
from pathlib import Path
import numpy as np,pandas as pd
import argparse
from lista import sequenza

def calcola(chiusure,aperture,graduatoria,data,inizio='2023-01-01'):
 t=pd.Timestamp(data);inizio=pd.Timestamp(inizio)
 if t.tz is not None or t.normalize()!=t:raise ValueError('Data locale senza ora')
 for p in (chiusure,aperture):
  if not p.index.is_unique or not p.index.is_monotonic_increasing or not p.columns.is_unique or p.index.tz is not None:raise ValueError('Date locali ordinate uniche e codici univoci')
  if not p.index.equals(p.index.normalize()):raise ValueError('Date senza ora')
 x=chiusure.loc[chiusure.index<t];y=aperture.loc[aperture.index<t]
 if not x.index.equals(y.index) or not x.columns.equals(y.columns):raise ValueError('Allineare le due matrici per data e codice')
 d=x.index.append(pd.DatetimeIndex([t]));tick=x.columns
 tt=np.flatnonzero(~d.to_period('W-SUN').duplicated()&(d>=inizio))
 if len(tt)<2 or tt[-1]!=len(x) or tt[0]<84:raise ValueError('Fornire uno storico prima della prima lettura e indicare la prima seduta della settimana')
 c=x.to_numpy(float);op=y.to_numpy(float);obs=np.isfinite(op)&(op>0)
 if (np.isfinite(c)&(c>0)).sum(1)[:tt[0]].max()<1:raise ValueError('Storico insufficiente')
 g=graduatoria.copy()
 g['data']=pd.to_datetime(g.data);g=g.loc[g.data<t].copy()
 if (pd.to_datetime(g.nota_il)>=g.data).any() or g.nota_il.isna().any():raise ValueError('Serve una graduatoria nota prima della seduta di riferimento')
 orig=np.flatnonzero(~d.to_period('M').duplicated())
 if not g.data.isin(d[orig]).all() or g.duplicated(['data','ticker']).any() or not g.ticker.isin(tick).all() or not np.isfinite(g.posizione).all():raise ValueError('Ranghi mensili o identificativi incoerenti')
 ordini={str(dt.to_period('M')):tick.get_indexer(a.sort_values(['posizione','ticker']).ticker) for dt,a in g.groupby('data')}
 if not all(str(d[k].to_period('M')) in ordini for k in orig if k+20<len(x)):raise ValueError('Manca una graduatoria mensile maturata')
 state,n,s,stop,_,u,_=sequenza(c,op,obs,d,tt,ordini)
 q,b=state[-1];prima=state[-2,1];entra=b&~prima;esce=~b&prima
 return pd.DataFrame(dict(ticker=tick,lettura=t,vigilia=d[-2],ultimo_esito=d[u[-1]],sospesa=stop[-1],Q=q,n=n[-1],score=s[-1],stato=b,ammesso=b&~stop[-1],entra=entra,esce=esce,rientra=entra&state[:-1,1].any(0)))

def test():
 from select182 import ranks
 for m in ['TR','EU','USA']:
  p=np.load('tmp/prices_'+m+'.npz');l=np.load('tmp202b/lista_'+m+'.npz');d=pd.DatetimeIndex(l['dates']);nomi=pd.Index(l['tickers']);N=len(nomi)
  c=pd.DataFrame(np.where(p['low_observed'][:,:N],p['close'][-len(d):],np.nan),index=d,columns=nomi)
  op=pd.DataFrame(np.where(p['observed'][:,:N],p['O'][:,:N],np.nan),index=d,columns=nomi)
  ordini=ranks(m,None,nomi)
  # Calendario sintetico di disponibilità per il test dell'interfaccia. Le date vere sono verificate in select182.ranks.
  g=pd.concat([pd.DataFrame(dict(data=t,nota_il=t-pd.Timedelta(days=1),ticker=nomi[j],posizione=np.arange(len(j)))) for t in d[~d.to_period('M').duplicated()] for j in [ordini[str(t.to_period('M'))]]])
  for i in [0,77,147,*np.where(l['sospesa'])[0]]:
   k=l['ks'][i];x=calcola(c,op,g,d[k]);y=calcola(c.iloc[:k],op.iloc[:k],g[g.data<d[k]],d[k])
   pd.testing.assert_frame_equal(x,y)
   for key in ['entra','esce','rientra']:np.testing.assert_equal(x[key].values,l[key][i,1])
   np.testing.assert_equal(x.ammesso.values,l['mask'][2,k])
   np.testing.assert_allclose(x.score.values,l['score'][i],atol=1.e-14)
  print(m,'strumento B verificato')

if __name__=='__main__':
 import sys
 if '--test' in sys.argv:test();sys.exit()
 a=argparse.ArgumentParser(description=__doc__)
 for name in ['chiusure','aperture','graduatorie','data','destinazione']:a.add_argument(name)
 a.add_argument('--inizio',default='2023-01-01');v=a.parse_args()
 def leggi(p):return pd.read_csv(p,index_col=0,parse_dates=[0])
 x=calcola(leggi(v.chiusure),leggi(v.aperture),pd.read_csv(v.graduatorie,dtype={'ticker':str}),v.data,v.inizio)
 dest=Path(v.destinazione);dest.mkdir(parents=True,exist_ok=True)
 for name,y in [('registro',x),('ammessi',x[x.ammesso]),('movimenti',x[x.entra|x.esce])]:y.to_csv(dest/(name+'_'+v.data+'.csv'),index=False)
 print(v.data,'ammessi',x.ammesso.sum(),'ingressi',x.entra.sum(),'uscite',x.esce.sum())
