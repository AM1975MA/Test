import numpy as np,pandas as pd
from pathlib import Path
B=Path('W13');areas=['TR','USA','EU'];keys=['RU','RE','HU','HE']
G=np.array([[-1,0,1,0],[0,-1,0,1],[-1,1,0,0],[0,0,-1,1],[1,-1,-1,1],[-.5,-.5,.5,.5],[-.5,.5,-.5,.5],[-1,0,0,1]])
labels='sel_U sel_E gest_R gest_H interazione selezione gestione totale'.split()
rng=np.random.default_rng(13026)
ix=((rng.integers(34,size=(10000,6,1))+np.arange(6))%34).reshape(-1,36)[:,:34]
C=np.zeros((10001,34));np.add.at(C,(np.arange(10000)[:,None],ix),1);C[-1]=1
bands=[];effects=[];meta=[];years=[]
for folder in [B,B/'supp']:
 for kind in ['conti','scelte','mesi','interni','date','volumi']:
  df=pd.concat([pd.read_csv(folder/f'{m}_{kind}.csv') for m in areas],ignore_index=True)
  df.to_csv(folder/f'{kind}.csv',index=False)
 allc=pd.read_csv(folder/'conti.csv')
 for (m,scenario),t in allc.groupby(['area','scenario']):
  f=t.set_index('modello').loc[keys]
  for metric in ['CAGR','Sharpe','Sortino','DD']:
   y=G@f[metric].values
   assert abs(y[5]+y[6]-y[7])<1e-10
   effects.extend([[m,scenario,metric,label,z] for label,z in zip(labels,y)])
 pd.DataFrame(effects,columns='area scenario metrica effetto delta'.split()).to_csv(folder/'effetti.csv',index=False);effects=[]
for m in areas:
 nav=np.load(B/f'{m}_nav.npz')
 d=pd.DatetimeIndex(np.load('rebuild/senza/grid_'+m+'d2.npz')['dates'])
 mo=np.flatnonzero(~d.to_period('M').duplicated());start=mo[48]
 M=mo[48:]-start;yr=d[mo[48:-1]].year
 for scenario in ['base','combinato']:
  v=np.stack([nav[k+'_'+scenario] for k in keys],axis=1)
  r=v[1:]/v[:-1]-1
  count=(C@np.diff(M))[:,None]
  s=C@np.add.reduceat(r,M[:-1],axis=0);sq=C@np.add.reduceat(r*r,M[:-1],axis=0)
  sh=(s/count)*np.sqrt(252*(count-1)/(sq-s*s/count))
  bands.append(sh@G[:5].T);meta.extend([[m,scenario,label] for label in labels[:5]])
  for y in [2024,2025,2026]:
   for excl in [False,True]:
    mask=np.repeat((yr==y)^excl,np.diff(M));a=r[mask]
    z=np.sqrt(252)*a.mean(0)/a.std(0,ddof=1)
    for k,i,j in zip(keys,z,np.prod(1+a,axis=0)-1):years.append([m,scenario,y,excl,k,i,j])
b=np.column_stack(bands);x=b[-1];delta=b[:-1]-x;se=delta.std(0,ddof=1);q=np.quantile((abs(delta)/se).max(1),.95)
df=pd.DataFrame(meta,columns=['area','scenario','effetto']);df['delta']=x;df['inf']=x-q*se;df['sup']=x+q*se;df['critico']=q
df.to_csv(B/'bande.csv',index=False)
pd.DataFrame(years,columns='area scenario anno escluso modello Sharpe rendimento_cumulato'.split()).to_csv(B/'anni.csv',index=False)
print(df.round(3).to_string(index=False))
