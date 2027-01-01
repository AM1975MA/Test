from pathlib import Path
import pandas as pd,numpy as np,zipfile
H=Path('../ht')
with np.load(H/'base109/TR.npz') as z:dates=pd.DatetimeIndex(z['dates'])
ix=dates.get_loc('2020-01-02')
d=dates[ix-20:ix+20]
p=pd.read_csv(H/'controlli/rettifiche.csv').query("area=='TR'")
with np.load(H/'work/conto_TR/barre.npz') as z:m=z['med'][:20]
x=pd.read_csv('privati/cronologia_conto.csv').query("k<20").copy()
r=[]
with zipfile.ZipFile(next(Path('../verify').glob('OLC108*.zip'))) as arc:
 for (t,sym,j),g in x.groupby(['isin','simbolo','j']):
  b=pd.read_csv(arc.open('OLC108/data/prices/'+sym+'.csv.gz'),compression='gzip',parse_dates=['date']).set_index('date').reindex(d)
  fix=p[p.codice.eq(t)&p.data.isin(d.strftime('%Y-%m-%d'))]
  for l in fix.itertuples():b.loc[pd.Timestamp(l.data),['open','low','high','close','volume','observed']]=[l.o,l.l,l.h,l.c,l.v,True]
  vv=b.volume.where(b.observed.eq(True)&b.volume.gt(0)&b.low.gt(0)&b.high.ge(b.low)&b.close.gt(0)&b.open.gt(0)&(b.open<=b.high+1e-6)&(b.open>=b.low-1e-6),0.)
  for u in g.itertuples():
   med=vv.iloc[u.k:u.k+20].median()
   r.append(dict(isin=t,data=u.data,mediana_fisica=med,mediana_eq17=m[u.k,j],capienza=np.floor(.10*med),senza_invio=u.richieste==0))
a=pd.DataFrame(r);a.to_csv('privati/avvio.csv',index=False)
assert np.all(a.mediana_eq17==a.mediana_fisica)
b=dict(intenzioni=len(x),strumenti=x.j.nunique(),senza_mediana_F08=x.mediana.isna().sum(),senza_invio=a.senza_invio.sum(),positive=(a.capienza>0).sum(),diverse=(a.mediana_eq17!=a.mediana_fisica).sum(),dal=x.data.min(),al=x.data.max())
pd.DataFrame([b]).to_csv('out/avvio.csv',index=False);print(b)
