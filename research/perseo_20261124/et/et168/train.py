import sys,zipfile
from pathlib import Path
import numpy as np,pandas as pd
sys.path[:0]=['et167','et166']
from fit import panels
from data import prices
D=Path('et168')
def run(m):
 dates,names,o,c,v=prices(m)
 c[c<=0]=np.nan;o[o<=0]=np.nan
 r=np.diff(np.log(c),axis=0,prepend=np.nan)
 with zipfile.ZipFile('private/ETF/Perseo_Q_Ricerca_20261213.zip') as ar:
  op=pd.read_csv(ar.open('prova/out/e_apertura.csv')).query('market==@m')
 h=np.zeros((62,62));logs=[];pending=None;res=[];tot=0
 for j,day,X,y,raw,p,q in panels(m):
  ids=p['tick'];L,N=y.shape;tot+=N
  assert np.array_equal(dates[day].strftime('%Y-%m-%d'),q['ymd'])
  V=[]
  for k in (5,20,60):
   a=np.lib.stride_tricks.sliding_window_view(r[day[0]-k:day[-1],ids],k,axis=0)
   s=np.log(np.nanstd(a,axis=2).clip(.0001,.2)*100)
   s[(np.isfinite(a).sum(2)<.8*k)]=np.nan
   V.extend([s,s*s])
  x=np.dstack([X[:,:,:16],X[:,:,32:],*V]).reshape(-1,30)
  if pending is not None:
   a,b,e=pending;ok=(a+4<day[0])&np.isfinite(e)
   t=b[ok];T=np.column_stack([np.ones(len(t)),np.nan_to_num(t),np.isfinite(t),abs(e[ok])<=.003])
   h+=T.T@T;last=a[ok].max()+4
   pending=tuple(t[a+4>=day[0]] for t in pending)
  if j>=24:
   n=h[0,0];mu=h[0,1:31]/h[0,31:61].clip(1);freq=h[0,-1]/n
   U=np.vstack([np.zeros((1,30)),np.eye(30),-np.diag(mu)])
   cov=U.T@h[:61,:61]@U/n;sd=np.sqrt(cov.diagonal().clip(1e-14))
   rhs=(U.T@h[:61,-1])/n/sd;A=cov/np.outer(sd,sd)
   z=np.nan_to_num((x-mu)/sd);scores=[np.full(len(z),freq)]
   for ix in [np.arange(24),np.arange(24,30),np.arange(30)]:
    w=np.linalg.solve(A[np.ix_(ix,ix)]+np.eye(len(ix))*.01,rhs[ix])
    scores.append(z[:,ix]@w+freq)
   assert last<day[0] and np.isfinite(scores).all()
   dt=q['ymd'][0];hold=op[op.date==dt];pos=names[ids].get_indexer(hold.ticker)
   assert (pos>=0).all() and hold.weight.sum()<=1.00001
   weights=np.zeros_like(y);np.add.at(weights[0],pos,hold.weight)
   peak=np.maximum.reduce([c[np.minimum(day[:,None]+k,len(c)-1),ids]/o[day[:,None],ids]-1 for k in range(5)])
   ok=np.isfinite(y);assert np.all(peak[ok]>=y[ok]-1e-9)
   logs.append([j,n,last,day[0],N,L,ok.sum(),len(hold),freq])
   res.append(np.column_stack([np.full(L*N,j),np.repeat(day,N),np.tile(ids,L),weights.ravel(),y.ravel(),peak.ravel(),*scores]))
  new=np.repeat(day,N),x,y.ravel()
  pending=new if pending is None else tuple(np.concatenate([t,z]) for t,z in zip(pending,new))
 df=pd.DataFrame(logs,columns='j n last start N L valid holdings freq'.split())
 old=pd.read_csv(f'et167/train_{m}.csv')
 assert (df.n==old.training).all() and (df.n.diff().dropna()>0).all() and np.allclose(df.freq,old.hold)
 df.to_csv(D/f'train_{m}.csv',index=False)
 np.savez_compressed(D/f'pred_{m}.npz',a=np.vstack(res))
 print(m,tot,df.valid.sum(),df.holdings.sum())
if __name__=='__main__':run(sys.argv[1])
