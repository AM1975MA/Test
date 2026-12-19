import sys,zipfile
from pathlib import Path
import numpy as np,pandas as pd
sys.path[:0]=['et167','et166']
from fit import panels
from data import prices
D=Path('et169')
def update(h,x,t):
 z=np.column_stack([np.ones(len(x)),np.nan_to_num(x),np.isfinite(x),t])
 return z.T@z if h is None else h+z.T@z
def predict(h,x,vol=False):
 n=h[0,0];k=x.shape[1];b=2*k+1
 mu=h[0,1:k+1]/h[0,k+1:b].clip(1);freq=h[0,b:]/n
 U=np.vstack([np.zeros((1,k)),np.eye(k),-np.diag(mu)])
 cov=U.T@h[:b,:b]@U/n;sd=np.sqrt(cov.diagonal().clip(1e-14))
 rhs=(U.T@h[:b,b:])/n/sd[:,None];A=cov/np.outer(sd,sd)
 z=np.nan_to_num((x-mu)/sd);scores=[]
 for l in ([6,k] if vol else [k]):
  w=np.linalg.solve(A[:l,:l]+np.eye(l)*.01,rhs[:l])
  scores.append(z[:,:l]@w+freq)
 return np.column_stack([np.broadcast_to(freq,(len(x),len(freq))),*scores])
def run(m):
 dates,names,o,c,v=prices(m)
 c[c<=0]=np.nan;o[o<=0]=np.nan
 r=np.diff(np.log(c),axis=0,prepend=np.nan)
 with zipfile.ZipFile('private/ETF/Perseo_Q_Ricerca_20261213.zip') as ar:
  op=pd.read_csv(ar.open('prova/out/e_apertura.csv')).query('market==@m')
 hs=[None]*3;logs=[];pending=None;res=[];tot=0
 for j,day,X,y,raw,p,q in panels(m):
  ids=p['tick'];L,N=y.shape;tot+=N
  assert np.array_equal(dates[day].strftime('%Y-%m-%d'),q['ymd'])
  V=[];S=[];M=[]
  for k in (5,20,60):
   a=np.lib.stride_tricks.sliding_window_view(r[day[0]-k:day[-1],ids],k,axis=0)
   cnt=np.isfinite(a).sum(2);sd=np.nanstd(a,axis=2)
   sd[cnt<.8*k]=np.nan
   s=np.log(sd.clip(.0001,.2)*100)
   V.extend([s,s*s]);S.append(sd*np.sqrt(cnt/(cnt-1).clip(1)));M.append(np.sum(a,axis=2))
  s5,s20,s60=S;s20[s20<=1e-10]=np.nan;s60[s60<=1e-10]=np.nan
  z=r[day[:,None]-1,ids]/s20
  ext=[s5/s20,s20/s60,s5/s60,z,abs(z),M[0]/s20,M[1]/s20,abs(M[0])/s20,abs(M[1])/s20,
       np.nanmax(abs(a[:,:,-5:]),axis=2)/s20,np.nanmean(a[:,:,-20:]==0,axis=2)]
  x=np.dstack([*V,X[:,:,:16],X[:,:,32:],*[e.clip(-10,10) for e in ext]]).reshape(L*N,-1)
  future=np.stack([r[np.minimum(day[:,None]+k,len(r)-1),ids] for k in range(5)])
  sd=future.std(0,ddof=1);ratio=sd/s20;ratio[~np.isfinite(y)]=np.nan
  hit=abs(future)>=2*s20;first=np.where(hit.any(0),hit.argmax(0)+1,0)
  if pending is not None:
   a,b,e,f=pending;ok=(a+4<day[0])&np.isfinite(e)
   last=a[ok].max()+4;assert last<day[0]
   hs[0]=update(hs[0],b[ok],np.column_stack([e[ok]<=.5,e[ok]>=1.5,e[ok]>=2,(e[ok]<=.5)&(abs(f[ok])<=.003)]))
   for l,mask in enumerate([ok&(f!=0),ok&(f!=0)&(e>=2)],1):
    hs[l]=update(hs[l],b[mask],f[mask]>0)
   pending=tuple(t[a+4>=day[0]] for t in pending)
  if j>=24:
   scores=np.column_stack([predict(h,x,l==0) for l,h in enumerate(hs)])
   assert np.isfinite(scores).all()
   dt=q['ymd'][0];hold=op[op.date==dt];pos=names[ids].get_indexer(hold.ticker)
   assert (pos>=0).all() and hold.weight.sum()<=1.00001
   weights=np.zeros_like(y);np.add.at(weights[0],pos,hold.weight)
   logs.append([j,*[h[0,0] for h in hs],last,day[0],N,L,np.isfinite(ratio).sum(),len(hold)])
   res.append(np.column_stack([np.full(L*N,j),np.repeat(day,N),np.tile(ids,L),weights.ravel(),y.ravel(),ratio.ravel(),s20.ravel(),(s5/s20).ravel(),(sd/s60).ravel(),first.ravel(),scores]))
  new=np.repeat(day,N),x,ratio.ravel(),y.ravel()
  pending=new if pending is None else tuple(np.concatenate([t,z]) for t,z in zip(pending,new))
 df=pd.DataFrame(logs,columns='j n sign explosions last start N L valid holdings'.split())
 assert (df.n.diff().dropna()>0).all() and (df.explosions.diff().dropna()>=0).all()
 df.to_csv(D/f'train_{m}.csv',index=False)
 np.savez_compressed(D/f'pred_{m}.npz',a=np.vstack(res))
 print(m,tot,df.valid.sum(),df.holdings.sum())
if __name__=='__main__':run(sys.argv[1])
