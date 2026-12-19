from learn import *
def auc(y,z,group,mask,L,K):
 # midrank with ties, per date and (within only) cluster
 g=group[mask];x=z[mask];up=y[mask]>0
 o=np.lexsort((x,g));g=g[o];x=x[o];up=up[o]
 n=len(o)
 if n==0:return np.full(L,np.nan)
 idx=np.flatnonzero(np.r_[True,(x[1:]!=x[:-1])|(g[1:]!=g[:-1]),True])
 rank=np.repeat((idx[:-1]+idx[1:]+1)/2,np.diff(idx))
 size=np.bincount(g,minlength=L*K);pos=np.bincount(g,weights=up,minlength=L*K)
 base=np.cumsum(size)-size
 score=np.bincount(g,weights=up*(rank-base[g]),minlength=L*K)-pos*(pos+1)/2
 den=pos*(size-pos)
 return np.nanmean((score/np.where(den>0,den,np.nan)).reshape(L,K),axis=1)
def run(m):
 rng=np.random.default_rng(165);rows=[];summ=[];tests=[];simple=[]
 cal=pd.read_csv(D/f'calendar_{m}.csv')
 for part in 'BI':
  pred=np.load(D/f'pred_{m}_{part}.npy');off=0
  for j in range(24,58):
   p=np.load(D/f'{m}{j}.npz');x=p[part];y=p['y'+part.lower()]
   L,N=y.shape;K=1 if part=='B' else int(cal.groups[j])
   group=np.arange(L)[:,None]*K+(np.zeros(N,int) if part=='B' else p['g'])
   ok=np.isfinite(y)&(y!=0);mask=ok&(x[:,:,0]<=0)
   q=pred[off:off+L*N].reshape(L,N,-1);off+=L*N
   yr=cal.date[j][:4]
   for l,name in enumerate(variants):
    z=q[:,:,l];yes=z>.5
    aa=auc(y,z,group,mask,L,K);ab=auc(y,z,group,ok,L,K)
    for t in range(L):
     use=mask[t];u=y[t]>0;w=yes[t]
     rows.append([m,part,j,yr,t,name,aa[t],ab[t],use.sum(),sum(use&u),sum(use&~u),sum(use&w&u),sum(use&~w&~u),sum(ok[t]&u),sum(ok[t]&~u),sum(ok[t]&u&w),sum(ok[t]&~u&~w)])
   for key,signal in [('broadening',x[:,:,5]>0),('majority',x[:,:,4]>0),('acceleration',x[:,:,2]>0),('PC1_up',x[:,:,8]>0),('PC1_accel',x[:,:,9]>0),('both',(x[:,:,5]>0)&(x[:,:,8]>0))]:
    for val in [False,True]:
     sel=mask&(signal==val)
     simple.append([m,part,j,yr,key,int(val),sel.sum(),(sel&(y>0)).sum()])
  assert off==len(pred)
 df=pd.DataFrame(rows,columns='m part j year t model auc allauc n up down tp tn U D P T'.split())
 df.to_csv(D/f'daily_{m}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 pd.DataFrame(simple,columns='m part j year signal yes n up'.split()).to_csv(D/f'signals_{m}.csv',index=False)
 for (part,model),g in df.groupby(['part','model']):
  for yr,h in [('overall',g),*list(g.groupby('year'))]:
   s=h.sum(numeric_only=True)
   summ.append([part,model,yr,len(h),h.auc.count(),s.n,s.up/s.n,h.auc.mean(),h.allauc.mean(),.5*(s.tp/s.up+s.tn/s.down),.5*(s.P/s.U+s['T']/s.D),s.tp/(s.tp+s.down-s.tn),s.tp/s.up])
  b=df[(df.part==part)&(df.model=='breadth')].reset_index(drop=True)
  d=g.auc.reset_index(drop=True)-b.auc
  agg=d.groupby(b.j).agg(['sum','count']).to_numpy()
  ix=((rng.integers(0,34,(2000,12,1))+np.arange(3))%34).reshape(2000,-1)[:,:34]
  samples=agg[ix].sum(1);lo,hi=np.quantile(samples[:,0]/samples[:,1],[.025/6,1-.025/6])
  tests.append([part,model,d.mean(),lo,hi,(agg[:,0]>0).sum()])
 pd.DataFrame(summ,columns='part model period dates scored n rate auc allauc BA BAall precision recall'.split()).to_csv(D/f'summary_{m}.csv',index=False)
 pd.DataFrame(tests,columns='part model change lo hi better'.split()).to_csv(D/f'tests_{m}.csv',index=False)
if __name__=='__main__':run(sys.argv[1])
