"""Riscontro dei dati privati W21, senza importare il motore delle tarature."""
from pathlib import Path
import numpy as np,pandas as pd
w=Path('W21');p=w/'privato'
f=pd.read_csv(p/'fit.csv',float_precision='round_trip')
df=pd.read_csv(p/'conti.csv',float_precision='round_trip')
assert __debug__
counter=np.zeros(4,int);maxerr=0;nov=0;reset=0
for (m,g),b in f.groupby(['area','gruppo']):
 with np.load(p/(g+'_'+m+'.npz')) as file:
  dt=pd.DatetimeIndex(file['dates']);start=int(file['start']);init=int(file['init'])
  mh=dt.to_period('M');m0=np.flatnonzero(~mh.duplicated())
  assert np.array_equal(file['cuts'],m0[47:81]) and np.array_equal(start+file['month'],m0[48:83])
  assert start==m0[48] and init==m0[27]
  best=file['chosen'];timeline=np.repeat(best,np.diff(m0[48:83]),axis=0)
  assert not best[:,2].any()
  for k,layer in enumerate(['L08','L09','L10','L11','L12','L13','L14']):
   t=b[b.layer==layer].sort_values('mese')
   assert np.array_equal(pd.to_datetime(t.mese),dt[m0[48:82]]) and np.array_equal(pd.to_datetime(t.taglio),dt[m0[47:81]])
   V=np.stack([file['past_D']]+[file['past_'+layer+'_'+str(j)] for j in range(1,4 if layer in ['L12','L13'] else 3)])
   # Ricalcolo per prodotto, senza logaritmi, oscurando la coda.
   for i,cut in enumerate(file['cuts']):
    z=V.copy();z[:,cut-init+1:]=np.nan
    nav=z[:,cut-init]
    high=np.maximum.accumulate(z,axis=1)
    utility=nav/10000*np.nanmin(z/high,axis=1)
    j=utility.argmax() if utility.max()>np.exp(.02)*utility[0] else 0
    assert j==best[i,k]==t.scelta.iloc[i]
    u=t.iloc[i][['u0','u1','u2','u3']].dropna().to_numpy(float)
    maxerr=max(maxerr,abs(u-np.log(utility)).max());counter[0]+=1
  for method,j in [('T',None)]+[('M%02d'%j,j-8) for j in range(8,15)]:
   for dim,id in [('stopcode',5),('gate',6)]:
    assert np.array_equal(file[method+'_'+dim],timeline[:,id] if j!=id else np.zeros(len(timeline)))
  for k in ['','_ritardo','_severo']:
   np.testing.assert_array_equal(file['T'+k],file['M10'+k])
   np.testing.assert_array_equal(file['D'+k],file['L10'+k])
   for name in ['T','R','D','R010','XD101']:
    path=file[name+k]
    cagr=100*np.expm1(np.log(path[-1]/10000)*365.2425/(dt[-1]-dt[start]).days)
    s=df[(df.area==m)&(df.gruppo==g)&(df.scenario==(k[1:] or 'base'))&(df.metodo==name)].iloc[0]
    assert abs(cagr-s.CAGR)<1e-10
    counter[1]+=1
   gates={};options=[0,-1,1];lag=int(bool(k))
   for order in file['T'+k+'_ord']:
    j=int(order['id']);day=int(order['day'])
    if order['stop']:
     gates[j]=(day,options[timeline[day-start-lag,6]])
     counter[2]+=1
    elif order['qty']>0 and j in gates:
     last,add=gates.pop(j)
     assert day>=last+2+add
     counter[3]+=1
     reset+=int(mh[day]!=mh[last])
assert maxerr<1e-11 and counter[0]==22134
print('Tarature riconciliate',counter[0],'errore massimo utilità',maxerr)
print('CAGR sui controlli e su T',counter[1],'stop T',counter[2],'riacquisti',counter[3],'in mesi successivi',reset)
print('L10 mai scelto. T = M10 e D = L10 su ogni traiettoria e scenario.')
# Diagnosi di attività, aggiunta descrittiva senza nuovi parametri o selezioni.
logs=[]
for m,x in df.query("scenario=='base' and gruppo!='FULL'").groupby('area'):
 for v,b in [('T','D'),('T','R'),('T','M13'),('T','M12'),('L13','D'),('L12','D'),('L12_2','D'),('XD101','D')]:
  a=x[x.metodo==v].set_index('gruppo');r=x[x.metodo==b].set_index('gruppo')
  diff=a.select_dtypes('number')-r.select_dtypes('number')
  logs.append([m,v,b,*diff[['CAGR','maxDD','Sharpe','vol','ordini','stop','costi']].median(),sum(diff.CAGR>1e-8),sum(diff.maxDD>1e-8),sum(diff.maxDD<-1e-8),a.stop.sum(),r.stop.sum()])
pd.DataFrame(logs,columns='area metodo controllo deltaCAGR deltaDD deltaSharpe deltaVol deltaOrdini deltaStop deltaCosti vince miglioraDD peggioraDD sommaStop sommaStopControllo'.split()).to_csv(w/'attivita.csv',index=False,float_format='%.10g')
