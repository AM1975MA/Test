from pathlib import Path
import numpy as np,pandas as pd,sys
sys.path.insert(0,'.')
from prova.rettifiche import carica
R=Path('eq17');T=Path('tmp17')
cat=pd.read_csv('inputs/Perseo_F29/frozen/project/u64/results/CATALOGO_TR.csv').set_index('isin')
if __name__=='__main__':
 gaps=[];tot=[]
 for m in ['EU','TR','USA']:
  a=carica(m);d=pd.DatetimeIndex(a['dates']);names=a['names'];sym=cat.loc[names].symbol.values if m=='TR' else names
  o,h,l,c,v=[a[k] for k in ['open','high','low','close','volume']];p=c>0
  internal=np.maximum.accumulate(p,0)&np.maximum.accumulate(p[::-1],0)[::-1]
  geo=(o>0)&(l>0)&(l<=np.minimum(o,c)+1e-6)&(h>=np.maximum(o,c)-1e-6)
  bad=p&(~geo|~(v>0));miss=~p&internal;ret=np.abs(np.log(c[1:]/c[:-1]));jump=np.vstack([np.zeros_like(p[0]),ret>np.log(1.25)]).astype(bool)
  print(m,c.shape,d[0],d[-1],miss.sum(),bad.sum(),jump.sum(),pd.Series(miss.sum(1),index=d).nlargest(8))
  print(pd.Series(sym).str.split('.').str[-1].value_counts().head())
  for i,j in zip(*np.where(miss|bad|jump)):
   gaps.append([m,names[j],sym[j],d[i],('vuoto' if miss[i,j] else 'geometria' if not geo[i,j] else 'volume' if not v[i,j]>0 else 'salto'),o[i,j],h[i,j],l[i,j],c[i,j],v[i,j]])
  for j,name in enumerate(names):
   tot.append([m,name,sym[j],p[:,j].sum(),miss[:,j].sum(),bad[:,j].sum(),jump[:,j].sum()])
 pd.DataFrame(gaps,columns='area codice symbol giorno tipo o h l c v'.split()).to_csv(T/'casi.csv',index=False)
 pd.DataFrame(tot,columns='area codice symbol presenti vuoti anomalie salti'.split()).to_csv(T/'universo.csv',index=False)
