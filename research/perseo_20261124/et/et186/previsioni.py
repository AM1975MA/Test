"""Stime su soli panieri di sviluppo ed esiti anteriori. Il confronto congelato mantiene anche la soglia originale."""
from origine import *
def reg(x,y,dates,xt,pair):
 valid=np.isfinite(x).all(-1)&np.isfinite(y)
 if pair:valid=np.broadcast_to(valid.all(2,keepdims=True),valid.shape)
 t=x[valid];b=y[valid];lab=dates[valid];_,i,n=np.unique(lab,return_inverse=True,return_counts=True)
 w=1/n[i]/len(n);mu=w@t;sd=np.sqrt(w@((t-mu)**2));sd[sd<1.e-10]=1.
 a=np.clip((t-mu)/sd,-3,3);v=w@a;q=w@b
 beta=np.linalg.solve(((a-v).T*w)@(a-v)+np.eye(a.shape[1]),((a-v).T*w)@(b-q))
 old=np.clip((a-v)@beta+q,0,1)
 if pair:old=old.reshape(-1,2).max(1);w=w[::2]*2
 # Stesso peso a ciascuna data per il quantile.
 order=np.argsort(old,kind='stable');level=old[order][np.searchsorted(np.cumsum(w[order]),.9)]
 new=np.clip((np.clip((xt-mu)/sd,-3,3)-v)@beta+q,0,1)
 if pair:new[~np.isfinite(new).all(2)]=np.nan
 return new,q,level,len(t),len(n)
def forecast6(m):
 a=np.load(T/f'input_{m}.npz');x=a['X'];u=a['U'];y=a['Y']
 ev=pd.read_csv(O/f'calendario_{m}.csv');clock=ev.clock.to_numpy()
 dates=pd.DatetimeIndex(np.load(W/f'prices_{m}.npz')['dates'])
 ks=ev.k.to_numpy();end=ks+5;months=dates.to_period('M').asi8
 pred=np.full_like(y,np.nan);thr=np.full((len(ev),3),np.nan);rate=thr.copy()
 logs=[]
 for mo in range(START-2,START+34):
  test=clock==mo
  first=np.where(months==mo)[0][0]
  take=end<first
  assert end[take].max()<min(ks[test])
  for j,(features,code) in enumerate([(x,0),(u[:,:,:2],slice(1,3)),(u[:,:,2],3)]):
   xx=features[TRN][:,take];yy=y[TRN][:,take,code]
   lab=np.broadcast_to(ks[take][None,:,None] if j==1 else ks[take],yy.shape)
   new,pr,cut,n,l=reg(xx,yy,lab,features[:,test],j==1)
   pred[:,test,code]=new;rate[test,j]=pr;thr[test,j]=cut
   logs.append([m,str(pd.Period(ordinal=mo,freq='M')),LABELS[j],str(dates[first].date()),str(dates[end[take].max()].date()),l,n,pr,cut])
 valid=ev.primario.to_numpy();assert np.isfinite(thr[valid]).all()
 hits=np.stack([pred[:,:,0]>thr[:,0],np.max(pred[:,:,1:3],2)>thr[:,1],pred[:,:,3]>thr[:,2]],2)
 sides=np.where(hits[:,:,1],np.where(pred[:,:,1]>pred[:,:,2],1,2),0)
 sides[pred[:,:,1]==pred[:,:,2]]=0;hits[:,:,1]=sides!=0
 np.savez_compressed(T/f'pred_{m}.npz',pred=pred,thr=thr,rate=rate,hits=hits,sides=sides)
 return logs
if __name__=='__main__':
 with mp.get_context('fork').Pool(3) as pool0:ls=pool0.map(forecast6,M)
 save6(pd.DataFrame(sum(ls,[]),columns='area mese oggetto inizio ultimoEsito date righe prevalenza soglia'.split()),'stime.csv')
