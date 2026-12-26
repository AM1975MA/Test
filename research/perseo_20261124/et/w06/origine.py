from pathlib import Path
import pandas as pd,numpy as np,zipfile
P=Path('W06')
def read(z,f):
 with zipfile.ZipFile(next(Path('input').rglob(z))) as b:
  g,=[g for g in b.namelist() if g.endswith('/'+f)]
  return pd.read_csv(b.open(g),compression='gzip' if f.endswith('.gz') else None)
old=read('*U40*.zip','LOCAL_SCORES.csv.gz')
usa=pd.concat([read('*OLC99*.zip','USA_SCORES.csv.gz'),read('*OLC100_FORWARD*.zip','USA_OLC19_CONTEXTUAL_FORWARD_SCORES.csv')])
usa=usa.rename(columns={'TOP2_CONTEXT_REVALUE_FUSION':'valore'})
t=pd.read_csv('U75.csv').query("date<'2026-11-02' and bps==15")
for k in ['known','latest_training_end','local_known']:assert (t[k].fillna('')<t.date).all()
out=[]
for m,p in zip(['USA','TR','EU'],['USA','','EU']):
 if m!='USA':
  a=old.query('market==@m')
  scores=pd.concat([a,pd.read_csv('TR.csv.gz' if m=='TR' else 'EU.csv').query("signal_date>@a.signal_date.max()")]).rename(columns={'score':'valore'})
 else:scores=usa
 s=scores.pivot(index='signal_date',columns='ticker',values='valore').sort_index()
 h=pd.concat(pd.read_csv(k) for k in sorted(Path('workhist').glob(p+'CANDIDATI_20*.csv.gz')))
 for day,x in h[h.date<'2026-11-02'].groupby('date'):
  sig=s.index[s.index.searchsorted(day)-1]
  assert x.score_date.eq(sig).all() and (x.known<day).all()
  y=s.loc[sig].reindex(x.ticker).to_numpy();assert len(y)==len(x)
  ok=x.eligible.to_numpy()
  rank=pd.Series(np.where(ok,y,np.nan)).rank(method='max',ascending=False).fillna(0).to_numpy()
  err=abs(x.score.to_numpy()-y)
  diff=rank!=x['rank'].fillna(0).to_numpy()
  out.append([m,day,sig,len(x),sum(ok),np.nanmax(err),sum(~np.isclose(x.score,y,atol=1.e-9,rtol=0,equal_nan=True)),sum(diff),sum(diff&(rank>0)&(rank<=10))])
r=pd.DataFrame(out,columns='area formazione punteggio righe ammessi errore errori ranghi primi10'.split())
print(r.groupby('area').sum(numeric_only=True),r.errore.max(),t.groupby('market').size())
r.to_csv(P/'origine.csv',index=False)
assert r.errori.sum()==0 and r.ranghi.sum()==0 and len(r)==246
