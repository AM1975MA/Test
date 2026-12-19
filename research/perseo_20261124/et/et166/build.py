from data import *
D=Path('et166')
def spectral(a):
 # standardized 63-day family matrix
 x=a-np.nanmean(a,axis=0);x=np.nan_to_num(x)
 x=x/np.linalg.norm(x,axis=0).clip(1e-10)
 if x.shape[1]>63:
  val,U=np.linalg.eigh(x@x.T);v=x.T@U[:,-1]/np.sqrt(max(val[-1],1e-10))
 else:
  val,U=np.linalg.eigh(x.T@x);v=U[:,-1]
 p=val.clip(0)/max(val.sum(),1e-10);n=len(v)
 stats=np.array([p[-1],-p@np.log(p.clip(1e-15))/np.log(n),np.log(val[-1].clip(1e-10)/val[-2].clip(1.e-10)),1/(n*max(np.sum(v**4),1.e-10))])
 return stats,v
def group(A,inv,n):
 H=np.zeros((len(inv),n));H[np.arange(len(inv)),inv]=1
 return np.nan_to_num(A)@H/np.maximum(np.isfinite(A)@H,1) + np.where(np.isfinite(A)@H>0,0,np.nan)
def dev(y,h,f):
 # forecast expected 5-day return from contemporaneous peer factor
 ok=np.isfinite(y[:63])&np.isfinite(h[:63])
 n=ok.sum(0).clip(1)
 a=np.where(ok,y[:63],0);b=np.where(ok,h[:63],0)
 mu=a.sum(0)/n;mh=b.sum(0)/n
 a=(a-mu)*ok;b=(b-mh)*ok
 den=(b*b).sum(0);beta=(a*b).sum(0)/den.clip(1e-14)
 noise=np.sqrt(((a-beta*b)**2).sum(0)/n)
 z=(y[63:].sum(0)-5*mu-beta*(h[63:].sum(0)-5*mh))/(noise.clip(1.e-10)*np.sqrt(5))
 return np.where((noise>1.e-6)&(den>1e-12)&(n>=50)&f,z,np.nan)
def run(m):
 dates,names,o,c,v=prices(m)
 c[c<=0]=np.nan;o[o<=0]=np.nan;r=np.diff(np.log(c),axis=0,prepend=np.nan)
 F=load('forecast');F=F[F.ok&(F.market==m)]
 tab=[]
 for j,dt in enumerate(sorted(F.date.unique())):
  p=np.load(f'et165/{m}{j}.npz');g=p['g'];ids=p['tick'];i=int(p['first']);L,N=p['yi'].shape;K=p['yb'].shape[1]
  assert dates[i]==pd.Timestamp(dt) and np.array_equal(names[ids],F[F.date==dt].sort_values('ticker').ticker.values)
  f=F[F.date==dt].sort_values('ticker').family_id.values
  A=r[i-68:i+L-1,ids];S=np.zeros((L,K,9));Z=np.full((L,N,2),np.nan)
  for k in range(K):
   ix=np.where(g==k)[0];u,inv=np.unique(f[ix],return_inverse=True);n=len(u)
   assert n>=2
   y=A[:,ix];H=group(y,inv,n)
   spec=[spectral(H[t:t+63]) for t in range(L+5)]
   for t in range(L):
    old,w=spec[t];new,q=spec[t+5]
    S[t,k]=np.r_[new,new-old,np.arccos(np.clip(abs(q@w),0,1))]
    a=H[t:t+68];sd=np.nanstd(a[:63],axis=0).clip(1e-8)
    x=np.nan_to_num(a/sd)*w
    pc=x.sum(1)[:,None]-x
    valid=np.isfinite(a);others=valid.sum(1)[:,None]-valid
    simple=(np.nansum(a,axis=1)[:,None]-np.nan_to_num(a))/np.maximum(others,1)
    enough=others>=np.maximum(1,np.ceil(.6*(n-1)))
    for l,h in enumerate([pc,simple]):
     Z[t,ix,l]=dev(y[t:t+68],np.where(enough,h,np.nan)[:,inv],np.ones(len(ix),bool))
  day=np.arange(i,i+L)[:,None];b=ids[None,:]
  logs=[]
  for h in range(5):
   t=np.minimum(day+h,len(c)-1)
   logs.append(np.where((day+h<len(c))&(v[t,b]>0),np.log(c[t,b]/o[day,b]),np.nan))
  path=np.mean(logs,axis=0);end=np.where(np.isfinite(path),logs[-1],np.nan)
  np.savez_compressed(D/f'{m}{j}.npz',S=S.astype('f'),Z=Z.astype('f'),path=path,end=end,ymd=dates[i:i+L].strftime('%Y-%m-%d').to_numpy(dtype='U10'))
  tab.append([j,dt,N,K,L,np.isfinite(Z[:,:,0]).sum(),np.isfinite(end).sum()])
  if j%15==0:print(m,j,flush=True)
 pd.DataFrame(tab,columns='j dt n groups days signals valid'.split()).to_csv(D/f'calendar_{m}.csv',index=False)
if __name__=='__main__':run(sys.argv[1])
