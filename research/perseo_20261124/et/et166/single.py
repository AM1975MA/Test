from groups import *
def single(m):
 rng=np.random.default_rng(2166)
 rows=[];daily=[];dist=[];count=total=0
 F=load('forecast');F=F[F.ok&(F.market==m)]
 dates=sorted(F.date.unique());prev={}
 for j in range(24,58):
  p=np.load(f'et165/{m}{j}.npz');q=np.load(D/f'{m}{j}.npz')
  g=p['g'];ids=p['tick'];risk=p['risk'];vol,beta=risk.T
  fam=F[F.date==dates[j]].sort_values('ticker').family_id.to_numpy()
  z=q['Z'];end=q['end'];path=q['path'];rel=p['yi']
  total+=end.size;count+=np.isfinite(end).sum()
  L,N=end.shape;K=g.max()+1
  prevz=np.vstack([np.array([prev.get(k,[np.nan,np.nan]) for k in ids])[None,:,:],z[:-1]])
  prev=dict(zip(ids,z[-1]))
  pools={}
  for k in range(K):
   ix=np.where(g==k)[0]
   for i in ix:
    pools[i]=ix[(fam[ix]!=fam[i])&(abs(beta[ix]-beta[i])<=.25)&(abs(np.log(vol[ix]/vol[i]))<=np.log(1.25))]
  for t in range(L):
   y=end[t];d=int(p['first'])+t
   for l,typ in enumerate(['PCA','mean']):
    a=z[t,:,l];valid=np.isfinite(y)&np.isfinite(a)
    for th,mode in [(1,'regular'),(2,'extreme'),(1,'cross')]:
     means=[]
     for sign in [1,-1]:
      event=(sign*a>=th)
      if mode=='cross':event&=sign*prevz[t,:,l]<1
      ix=np.where(event&valid)[0];r=y[ix]
      weights=np.bincount(g[ix],minlength=K)
      means.append(np.bincount(g[ix],weights=r,minlength=K)/np.where(weights>0,weights,np.nan))
      rr=rel[t,ix]
      rows.append([j,d,q['ymd'][t],typ,mode,sign,event.sum(),len(ix),sum(r>0),r.sum(),np.expm1(r).sum(),path[t,ix].sum(),np.isfinite(rr).sum(),np.nansum(rr),sum(rr>0),sum(np.expm1(r)>.003)])
      if mode=='regular' and l==0:
       matched=[];random=np.zeros(1000)
       for i in ix:
        pool=pools[i];pool=pool[np.isfinite(y[pool])]
        if len(pool):
         matched.append(y[i]);random+=y[pool[rng.integers(len(pool),size=1000)]]
       if matched:dist.append([j,d,sign,len(matched),sum(matched),*random])
     diff=means[0]-means[1]
     if np.isfinite(diff).any():daily.append([j,d,q['ymd'][t],typ,mode,np.isfinite(diff).sum(),np.nanmean(diff)])
 df=pd.DataFrame(rows,columns='j day dt type mode side signals n up log ret area nrel rel relup win'.split())
 df.to_csv(D/f'events_{m}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 a=pd.DataFrame(daily,columns='j day dt type mode groups spread'.split());a.to_csv(D/f'daily_{m}.csv',index=False)
 out=[]
 for key,h in df.groupby(['type','mode','side']):
  s=h.sum(numeric_only=True)
  out.append([*key,s.signals,s.n,s.up/s.n,1e4*s.ret/s.n,1e4*s.area/s.n,1e4*s.rel/s.nrel,s.relup/s.nrel,s.win/s.n])
 pd.DataFrame(out,columns='type mode side signals n up pb area rel relup after_cost_positive'.split()).to_csv(D/f'events_summary_{m}.csv',index=False)
 res=[]
 for key,h in a.groupby(['type','mode']):
  lo,hi=ci(h.spread,h.j)
  yearly=h.groupby(h.dt.str[:4]).spread.mean().to_numpy()
  res.append([*key,len(h),h.groups.sum(),h.spread.mean()*1e4,lo*1e4,hi*1e4,*(yearly*1e4)])
 pd.DataFrame(res,columns='type mode dates groups pb lo hi Y24 Y25 Y26'.split()).to_csv(D/f'spread_{m}.csv',index=False)
 dist=np.array(dist);other=[]
 for side in [1,-1]:
  sub=dist[dist[:,2]==side];n=sub[:,3].sum();s=sub[:,4].sum()/n;paths=sub[:,5:].sum(0)/n
  den=df.query("mode=='regular' and type=='PCA' and side==@side").n.sum()
  other.append([side,n,n/den,s*1e4,paths.mean()*1e4,(s-paths.mean())*1e4,sum(paths>=s)])
 pd.DataFrame(other,columns='side count coverage log_pb control delta reached'.split()).to_csv(D/f'matched_{m}.csv',index=False)
 np.save(D/f'random_{m}.npy',dist.astype('f'))
 print(m,count,total)
if __name__=='__main__':single(sys.argv[1])
