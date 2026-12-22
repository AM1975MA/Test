import numpy as np,pandas as pd
from pathlib import Path
src=Path('Perseo_J15/J15_aggregati.csv')
if not src.exists():src=Path('J15/J15_aggregati.csv')
df=pd.read_csv(src);x=df.to_numpy();assert len(df)==34
out=[]
for k in (3,6):
 rng=np.random.default_rng(15200+k)
 ix=((rng.integers(34,size=(5000,(34+k-1)//k,1))+np.arange(k))%34).reshape(5000,-1)[:,:34]
 b=np.nanmean(x[ix],axis=1)
 mu=np.nanmean(x,axis=0);se=b.std(0,ddof=1)
 active=se>1.e-10
 t=np.abs((b[:,active]-mu[active])/se[active]);mx=t.max(1);crit=np.quantile(mx,.95)
 for j,name in enumerate(df):
  if not active[j]:continue
  p=(1+np.sum(mx>=abs(mu[j]/se[j])))/5001
  out.append([name,k,df[name].count(),mu[j],mu[j]-crit*se[j],mu[j]+crit*se[j],p,crit])
a=pd.DataFrame(out,columns='test blocco n stima basso alto p_corretto critico'.split())
dest=src.with_name('J15_bande.csv');a.to_csv(dest,index=False,float_format='%.10g')
assert len(pd.read_csv(dest))==len(a)
print(x.shape,a.shape);print(a[a.test.isin(['catalogo_J15_UNICA','panieri_J15_UNICA','catalogo_b','catalogo_q','catalogo_L13_UNICA','catalogo_J15_X'])].round(5).to_string(index=False))

