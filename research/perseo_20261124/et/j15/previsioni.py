import numpy as np,pandas as pd
from scipy.stats import rankdata
def weights(f):
 _,i,n=np.unique(f,return_inverse=True,return_counts=True)
 return 1/(len(n)*n[i])
def qtile(x,w):
 i=np.argsort(x)
 return x[i[np.searchsorted(np.cumsum(w[i]),np.array([.1,.9])*w.sum())]]
def top(ids,f,n=2):
 _,i=np.unique(f[ids],return_index=True)
 return ids[np.sort(i)[:n]]
def score(a,q,y):
 return (a*q-(y>=.03))**2+(1-a-(abs(y)<.03))**2+(a*(1-q)-(y<=-.03))**2
def inter(l,h,y):
 return h-l+10*(np.maximum(0,l-y)+np.maximum(0,y-h))
def one(m,horizon=34,save=True):
 u=np.load('priv2/'+m+'.npz');p=np.load('priv3/pred'+m+'.npz');x=u['X'];bits=u['bits'];g=list(u['groups'])
 np.testing.assert_array_equal(x[:,4],p['mgr'][:,2])
 y=np.load('priv3/y'+m+'.npy');r=p['pq'][:,0];D=pd.read_csv('s3/log'+m+'.csv')
 assert (D.last_exit<D.cutoff).all() and (D.date==u['dates']).all()
 N=len(u['names']);P=np.load('tmp201/piani_'+m+'.npz')
 d=np.load('tmp/prices_'+m+'.npz')
 dates=d['dates'].astype('datetime64[D]');ii=np.searchsorted(dates,u['dates'].astype('datetime64[D]'))
 assert np.all(dates[ii]==u['dates'].astype('datetime64[D]')) and np.isin(ii,P['ix']).all()
 assert np.array_equal(u['names'],d['tickers'][:-2])
 pairs=P['ids'][:91];pairs=pairs[:,[0,4]][:,:,ii,:]
 data=[];past=[];audit=[];ranks=[];store=np.full((34,N+1),np.nan);pred=[]
 for t in range(horizon):
  z=x[:,-1]==t;f=x[z,2].astype(int);ids=x[z,1].astype(int);b=bits[:,z];y0=y[z]
  def mask(tag):return (b&(1<<g.index(tag)))!=0
  l=[v for v in past if v[0]<D.cutoff[t]]
  A=(x[z,7]+x[z,5])/2;B=x[z,5];prior=r[z,0,1];S=r[z,2,1]
  assert np.ptp(prior)<1e-10
  monthly=[v[1] for v in l if np.isfinite(v[1])]
  c=(12*prior+sum(monthly))/(12+len(monthly))
  q=np.clip(c+.5*(S-prior)*mask('A2_dec')[-1],0,1)
  mu=np.array([ (12*a+sum(v[2][k] for v in l if np.isfinite(v[2][k])))/(12+sum(np.isfinite(v[2][k]) for v in l)) for k,a in enumerate([-.06,0,.06])])
  est=A*(q*mu[2]+(1-q)*mu[0])+(1-A)*mu[1];store[t,ids]=est
  sigma=x[z,3]*np.sqrt(20)
  if len(l)>=6:
   a,h=qtile(np.concatenate([v[3] for v in l]),np.concatenate([v[4] for v in l]))
  else:a,h=-1.28155,1.28155
  lo=est+a*sigma;hi=est+h*sigma
  assert np.isfinite(est+lo+hi).all() and (lo<=hi).all()
  audit.append([m,t,D.date[t],D.cutoff[t],max([v[0] for v in l],default=-1),len(l),a,h,prior[0],c[0],*mu])
  pred.append(np.c_[np.full(len(ids),t),ids,A,c,q,est,lo,hi])
  # Solo da qui vengono valutati gli esiti di t.
  good=np.isfinite(y0);ex=good&(abs(y0)>=.03)
  def fm(y,s):return y[s]@weights(f[s]) if s.any() else np.nan
  ca=[fm(y0,s) for s in [y0<=-.03,good&~ex,y0>=.03]]
  past.append((D.cutoff[t]+19,fm(y0>0,ex),ca,(y0[good]-est[good])/sigma[good],weights(f[good])))
  mat=np.column_stack([(B-ex)**2,(A-ex)**2,(prior-(y0>0))**2,(c-(y0>0))**2,(q-(y0>0))**2,score(B,prior,y0),score(A,q,y0),abs(y0),abs(y0-est),abs(y0)<=1.28155*sigma,(y0>=lo)&(y0<=hi),inter(-1.28155*sigma,1.28155*sigma,y0),inter(lo,hi,y0),score(A,c,y0),score(B,c,y0)])
  for tag in ['cat','F7','O_10','A2_dec']:
   for j,sel in enumerate(mask(tag)):
    s=sel&good;v=sel&ex
    if not s.any():val=np.full(mat.shape[1],np.nan)
    else:
     val=weights(f[s])@mat[s];val[2:5]=weights(f[v])@mat[v,2:5] if v.any() else np.nan
    data.append([m,tag,j,t,sel.sum(),s.sum(),v.sum(),*(val.tolist()),mat[s,6].mean() if s.any() else np.nan,mat[s,5].mean() if s.any() else np.nan,(mat[s,5]-mat[s,6]).sum()])
  inv=np.full(N+1,-1);inv[ids]=np.arange(len(ids))
  for j,valid in enumerate(mask('common')):
   v=np.flatnonzero(valid);ro=rankdata(-x[z,8][v]);rn=.75*ro+.25*rankdata(est[v])
   O=v[np.argsort(-ro,kind='stable')];J=v[np.argsort(-rn,kind='stable')]
   def avg(k):return y0[k].mean() if (k>=0).all() and np.isfinite(y0[k]).all() else np.nan
   def ic(a):
    s=good[v]
    if s.sum()<3:return np.nan
    rr=rankdata(y0[v][s]);return np.corrcoef(rr,rankdata(a[s]))[0,1] if np.ptp(rr)>0 else np.nan
   o=top(O,f);new=top(J,f)
   u0,u1=inv[pairs[j,:,t]]
   sw=(np.r_[u0,u1]>=0).all() and set(u0)!=set(u1) and est[u1].mean()>est[u0].mean()+.005
   ranks.append([m,j,t,ic(ro),ic(rn),avg(O[:10]),avg(J[:10]),avg(o),avg(new),avg(O[:2]),int(set(new)!=set(o)),int(sw),avg(u0),avg(u1) if sw else avg(u0),len(set(J[:10])&set(O[:10]))])
 if save:
  pd.DataFrame(data,columns='area gruppo j t n obs ext amp0 amp q0 qc q b0 b mae0 mae cov0 cov is0 is bac bbc flat flat0 somma'.split()).to_csv('private/score'+m+'.csv',index=False)
  pd.DataFrame(audit,columns='area t data cut ultimo mesi l h q0 C basso centro alto'.split()).to_csv('J15/tempi'+m+'.csv',index=False)
  pd.DataFrame(ranks,columns='area j t ic0 ic top0 top rosa0 rosa doppio cambi sw u x comune'.split()).to_csv('private/rank'+m+'.csv',index=False)
  np.savez_compressed('private/forecast'+m+'.npz',est=store,pre=np.vstack(pred),ix=ii)
 return np.vstack(pred)
if __name__=='__main__':
 for m in ['TR','EU','USA']:
  a=one(m);print(m,a.shape,flush=True)

