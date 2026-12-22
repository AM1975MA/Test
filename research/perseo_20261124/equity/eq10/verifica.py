"""Audit separato del calendario, prezzi, azioni, NAV e confronti. Nessun richiamo al simulatore."""
import numpy as np,pandas as pd
from pathlib import Path
src=Path('eq10');tmp=Path('tmp10')
read=lambda key:pd.read_csv(src/(key+'.csv'))
q=read('conti');r=read('confronti')
mm=np.load('tmp201/piani_TR.npz')['mesi'][24:]
dates=pd.DatetimeIndex(np.load('tmp/prices_TR.npz')['dates'])
z=np.load('tmp201/olc.npz');cols=z['ids'];op,lo,hi,cl,vol,div,sp,obs=np.moveaxis(z['raw'],2,0)
ok=(obs==1)&(vol>0)&(lo>0)&(hi>=lo)&(cl>0)&(op>0)&(op<=hi+1e-6)&(op>=lo-1e-6)
pc=pd.DataFrame(np.where(ok,cl,np.nan)).ffill().shift().values
mark=pd.DataFrame(np.where((op>0)&(pc>0),op,np.nan)).ffill().fillna(1).values
med=np.zeros_like(vol)
for k in range(mm[0],len(dates)):med[k]=np.median(np.where(ok[k-20:k],vol[k-20:k],0),axis=0)
a=np.load('tmp08/TR_input.npz');b=int(a['bm']);C=pd.Series(a['C'][:,b]).where(a['closed'][:,b]).ffill()
log=np.log(C).diff()
alt=(.5*(log.rolling(21).std()/log.rolling(126).std())**2).shift().clip(upper=1)
np.testing.assert_allclose(alt.iloc[mm[0]-1:],read('intensita')['lambda'],rtol=0,atol=1e-10)
E=read('episodi').query("metodo=='apertura'")
assert not E.duplicated(['conto','modello','data']).any()
np.testing.assert_allclose(alt.values[dates.get_indexer(E.inizio)],E.intensita,rtol=0,atol=1e-10)
np.testing.assert_allclose(1-E.intensita*(1-E.fattore),E.modulato,rtol=0,atol=1e-10)
out=[]
for book in ['L','P']:
 data=dict(np.load(tmp/('apertura_'+book+'.npz')))
 f=q[(q.metodo=='apertura')&(q.conto==book)].reset_index(drop=True)
 k=data['day'].astype(int);col=np.searchsorted(cols,data['id']);assert (cols[col]==data['id']).all()
 assert (data['qty']<=np.floor(med[k,col]*(.01 if book=='P' else .05))).all()
 spot=np.where(data['stop']==1,data['price'],op[k,col])
 np.testing.assert_allclose(spot,data['price'],rtol=0,atol=1e-8)
 ranges=np.r_[0,data['sizes'].cumsum()]
 totals=data['nav'].reshape(-1,35)
 err=0
 for i,v in enumerate(f.itertuples()):
  sl=slice(ranges[i],ranges[i+1]);D=k[sl];j=col[sl];qty=data['qty'][sl];px=spot[sl]
  assert v.ordini==len(D) and v.stop==data['stop'][sl].sum()
  costs=1+abs(qty*px)*((.003 if v.scenario in ('costo','congiunto') else .0015)+.005*((book=='P')&(-qty>.05*med[D,j]+1e-7)))
  assert np.max(abs(data['fee'][sl]-costs))<1e-7
  u,inverse=np.unique(j,return_inverse=True)
  flows=np.zeros((len(dates),len(u)))
  np.add.at(flows,(D,inverse),qty)
  holdings=np.cumsum(flows,axis=0)[:-1]
  assert holdings.min()>=0
  changes=(holdings*(np.diff(mark[:,u],axis=0)+np.nan_to_num(div[1:,u]))).sum(1)
  changes-=np.bincount(D,qty*(px-mark[D,j])+costs,minlength=len(dates)-1)
  portfolio=10000+np.r_[0,np.cumsum(changes)]
  err=max(err,abs(portfolio[mm]-totals[i]).max())
  assert abs(v.dd-(1-portfolio/np.maximum.accumulate(portfolio)).max())<1e-9
  assert abs(v.cagr-((portfolio[-1]/10000)**(365.2425/(dates[-1]-dates[mm[0]]).days)-1))<1e-9
 assert err<1e-6
 for rec in r[(r.metodo=='apertura')&(r.conto==book)].itertuples():
  def select(tag):return f[f.modello==tag].set_index(['paniere','scenario']).sort_index()
  lhs=select(rec.modello);rhs=select(rec.rif)
  g=(lhs.cagr-rhs.cagr).unstack()
  d=(lhs.dd-rhs.dd).unstack()
  wins=(g.base.iloc[1:]>1e-10).sum()
  assert wins==rec.vince_base and abs(g.base.iloc[1:].median()-rec.mediana_base)<1e-9
  sub=read('mesi').query("metodo=='apertura' and conto==@book and scenario=='base'").pivot(index='data',columns='modello',values='capitale')
  a1=(sub[rec.modello]/sub[rec.rif]).pct_change().dropna()+1
  trimmed=a1.sort_values().iloc[:-3].prod()*np.minimum(1,a1.nlargest(3)).prod()-1
  assert abs(trimmed-rec.senza3)<1e-8 and abs(a1.drop('2026-03-02').prod()-1-rec.senza_feb)<1e-8
  assert rec.passa==bool(g.loc[0].min()>=-1e-10 and g.base.loc[0]>=.01 and wins>45 and d.loc[0].max()<=.01+1e-10 and trimmed>1e-10)
 out.append([book,len(f),len(k),err,f.volume_zero.sum(),f.oltre_volume.sum(),9])
print(out)
pd.DataFrame(out,columns='conto percorsi eseguiti errore_massimo_eur volume_zero oltre_volume confronti'.split()).to_csv(src/'quadratura.csv',index=False)
