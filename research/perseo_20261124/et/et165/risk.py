from learn import *
def risk(m):
 rng=np.random.default_rng(1165)
 a=np.load(f'et164/pred_{m}.npy')[:,4,0]
 b,i=[np.load(D/f'pred_{m}_{part}.npy') for part in 'BI']
 r=[];random=[];u=v=0
 for j in range(24,58):
  p=np.load(D/f'{m}{j}.npz');g=p['g'];L,N=p['yi'].shape;K=p['yb'].shape[1]
  key=p['risk'];quant=np.nanquantile(key,[.25,.5,.75],axis=0)
  strata=(key>quant[:,None,:]).sum(0)@np.array([4,1])
  Y=np.load(f'et164/{m}{j}.npz')['Y'][:,0].reshape(L,N)
  for t in range(L):
   # equal weight of inter and intra decision scores, diagnostic only
   Z=b[v:v+K][g]+i[u:u+N]
   scores=np.column_stack([a[u:u+N],Z[:,2],Z[:,5]])
   y=Y[t];k=int(np.ceil(N*.1));sel=np.argsort(-scores,axis=0)[:k]
   sim=np.zeros((1000,3));cnt=sim.copy();flex=np.zeros(3)
   for s in np.unique(strata):
    ns=(strata[sel]==s).sum(0);mx=max(ns)
    if not mx:continue
    ys=y[strata==s];n=len(ys);flex+=ns*(ns<n)
    # random permutation prefixes shared between variants
    ids=rng.random((1000,n),dtype='f').argsort(1)[:,:mx]
    R=ys[ids]
    sim+=np.column_stack([np.zeros(1000),np.nancumsum(R,axis=1)])[:,ns]
    cnt+=np.column_stack([np.zeros(1000),np.cumsum(np.isfinite(R),axis=1)])[:,ns]
   paths=sim/np.where(cnt>0,cnt,np.nan);random.append(paths)
   for l,name in enumerate(['ET164','breadth','full']):
    obs=y[sel[:,l]];cl=np.nanmean(paths[:,l])
    r.append([m,j,t,t-L,name,np.nanmean(obs),np.nanmean(y),cl,np.isfinite(obs).mean(),cnt[:,l].mean()/k,flex[l]/k])
   u+=N;v+=K
 assert len(i)==len(a)==u and len(b)==v
 df=pd.DataFrame(r,columns='m j t end model top mean control coverage randcov flexible'.split())
 df.to_csv(D/f'risk_{m}.csv',index=False)
 rr=np.array(random);summary=[]
 for l,name in enumerate(['ET164','breadth','full']):
  h=df[df.model==name].reset_index(drop=True)
  for lag in ['daily',-3,-2,-1,0,1,2,3]:
   q=h if lag=='daily' else h[(h.end==lag)&(h.j<57)] if lag<0 else h[h.t==lag]
   q=q.dropna(subset=['top','control'])
   z=np.nanmean(rr[q.index,:,l],axis=0)
   summary.append([m,name,lag,len(q),(q.top-q['mean']).mean()*10000,(q.top-q.control).mean()*10000,q.coverage.mean(),q.randcov.mean(),q.flexible.mean(),int((z>=q.top.mean()).sum())])
 pd.DataFrame(summary,columns='m model lag days lift netrisk cov randcov flex reached'.split()).to_csv(D/f'control_{m}.csv',index=False)
 np.save(D/f'random_{m}.npy',rr.astype('f'))
if __name__=='__main__':risk(sys.argv[1])
