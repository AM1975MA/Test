import numpy as np,pandas as pd
from pathlib import Path
from previsioni import one
for area in ['TR','EU','USA']:
 y=np.load('priv3/y'+area+'.npy');z=np.load('private/forecast'+area+'.npz');pre=z['pre'];x=np.load('priv2/'+area+'.npz')
 hist=pd.read_csv('J15/tempi'+area+'.csv')
 assert (hist.ultimo<hist.cut).all()
 np.testing.assert_array_equal(one(area,7,False),pre[pre[:,0]<7])
 assert (x['X'][:,1]==pre[:,1]).all()
 # Controllo alternativo delle frequenze di segno ponderate.
 f=pd.DataFrame(dict(mese=pre[:,0],fam=x['X'][:,2],esito=y))
 v=f[abs(f.esito)>=.03].copy();v['hit']=v.esito>0
 C=v.groupby(['mese','fam']).hit.mean().groupby('mese').mean()
 for row in hist.itertuples():
  sub=C.reindex(hist.index[hist.cut+19<row.cut]).dropna()
  assert abs((12*row.q0+sub.sum())/(12+len(sub))-row.C)<1e-10
 print(area,len(y),'prefisso 7 e 34 frequenze verificate')
a=np.load('private/TRaperturaP.npz')
V=a['nav'];M=a['models'];days=a['dates']
b=np.load('privB/TRaperturaP.npz')
np.testing.assert_array_equal(V[90,0,3],b['nav'][90,5,3])
rows=[]
for k in [3,6]:
 rng=np.random.default_rng(15200+k)
 ix=((rng.integers(34,size=(5000,(34+k-1)//k,1))+np.arange(k))%34).reshape(5000,-1)[:,:34]
 counts=np.eye(34)[ix].sum(1)
 y=(days[-1]-days[0])/np.timedelta64(1,'D')/365.2425
 sims=[];points=[];keys=[]
 for s in [0,3]:
  returns=np.diff(np.log(V[:,:,s]),axis=2)
  sim={};obs={}
  for i in [0,1,3,8]:
   sim[i]=np.expm1(counts@returns[:,i].T/y)
   obs[i]=np.expm1(returns[:,i].sum(1)/y)
  for i,j in [(1,0),(3,0),(8,0),(3,1),(8,1)]:
   for label,fun in [('catalogo',lambda x:x[...,90]),('panieri',lambda x:np.median(x[...,:90],axis=-1))]:
    sims.append(fun(sim[i]-sim[j]));points.append(fun(obs[i]-obs[j]));keys.append([k,s,label,M[i],M[j]])
 t=np.array(points);v=np.stack(sims);sd=v.std(1,ddof=1);crit=np.quantile((abs(v-t[:,None])/sd[:,None]).max(0),.95)
 for key,r,l,h in zip(keys,t,t-crit*sd,t+crit*sd):rows.append(key+[r,l,h])
pd.DataFrame(rows,columns='blocco scenario tipo modello base delta minimo massimo'.split()).to_csv('J15/diagnosi_CAGR.csv',index=False)
print('CAGR diagnostico, 20 confronti per lunghezza, intervalli simultanei')
