from groups import *
from pathlib import Path
for m in ['USA','EU','TR']:
 s=pd.read_csv(D/f'group_{m}.csv').query("model=='base'").copy()
 print(m,'phases',s.groupby(s.day%5).hit.mean().round(3).to_list(),'renewal',s[s.t==0].hit.mean())
 r=pd.read_csv(D/f'spread_{m}.csv')
 a=pd.read_csv(D/f'daily_{m}.csv').query("mode=='regular'").pivot(index='day',columns='type',values='spread')
 t=pd.read_csv(D/f'daily_{m}.csv').groupby('day').j.first()
 diff=a.PCA-a['mean']
 print('pca-mean',diff.mean()*1e4,ci(diff,t)*1e4,'phases',a.PCA.groupby(a.index%5).mean().values*1e4)
 events=[];spread=[];audit=[];prior={}
 F=load('forecast');F=F[F.ok&(F.market==m)]
 dates,names,o,c,v=prices(m);c[c<=0]=np.nan
 R=np.diff(np.log(c),axis=0,prepend=np.nan)
 train=pd.read_csv(D/f'train_{m}.csv')
 assert train.n.is_monotonic_increasing and (train['last']<train.start).all()
 base=np.load(D/f'pred_{m}.npy')[:,0]
 assert np.max(abs(base-np.load(f'et165/pred_{m}_B.npy')[:,2]))<1e-6
 for j in range(24,58):
  p=np.load(f'et165/{m}{j}.npz');q=np.load(D/f'{m}{j}.npz');g=p['g'];ids=p['tick']
  z=q['Z'][:,:,0];y=q['end'];L,N=z.shape;i=int(p['first'])
  fam=F[F.date==sorted(F.date.unique())[j]].sort_values('ticker').family_id.to_numpy()
  h=np.vstack([np.array([prior.get(k,np.nan) for k in ids]),z[:-1]])
  prior=dict(zip(ids,z[-1]))
  # Independent reconstruction by SVD, sample of first signals
  for k in np.unique(g)[:3]:
   ix=np.where(g==k)[0];u,inv=np.unique(fam[ix],return_inverse=True)
   A=R[i-68:i,ids[ix]]
   if np.isfinite(A[:,0]).sum()<55:continue
   H=np.column_stack([np.nanmean(A[:,inv==l],axis=1) for l in range(len(u))])
   sd=np.nanstd(H[:63],0);num=np.isfinite(H).sum(1)-np.isfinite(H[:,inv[0]]);enough=num>=np.ceil(.6*(len(u)-1))
   if min(sd)<1e-9 or not np.isfinite(sd).all():continue
   _,sv,V=np.linalg.svd(np.nan_to_num((H[:63]-np.nanmean(H[:63],0))/sd)/np.sqrt(np.isfinite(H[:63]).sum(0)),full_matrices=False)
   if sv[0]-sv[1]<1e-6:continue
   w=V[0].copy();w[inv[0]]=0;peer=np.nan_to_num(H/sd)@w;good=np.isfinite(A[:63,0])&enough[:63]
   des=np.column_stack([np.ones(68),peer])
   res=A[:,0]-des@np.linalg.lstsq(des[:63][good],A[:63,0][good],rcond=None)[0]
   test=res[63:].sum()/np.sqrt(5)/res[:63][good].std()
   if np.isfinite(z[0,ix[0]]):
    assert abs(z[0,ix[0]]-test)<1e-5
    audit.append(abs(test-z[0,ix[0]]))
  for side in [1,-1]:
   for state,mask in [('out',side*(z-h)>0),('back',side*(z-h)<0),('first',side*h<1),('persistent',side*h>=1),('persistent_out',(side*h>=1)&(side*(z-h)>0)),('persistent_back',(side*h>=1)&(side*(z-h)<0))]:
    use=mask&(side*z>=1)&np.isfinite(y)
    for l in range(L):
     b=y[l,use[l]];r=p['yi'][l,use[l]]
     events.append([j,i+l,side,state,len(b),(b>0).sum(),np.expm1(b).sum(),np.nansum(r),np.isfinite(r).sum()])
 print('SVD',len(audit),max(audit))
 df=pd.DataFrame(events,columns='j day side state n up gain relative nr'.split())
 df.to_csv(D/f'dynamics_{m}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 u=df.groupby(['side','state']).sum(numeric_only=True)
 u['hit']=u.up/u.n;u['pb']=u.gain/u.n*1e4;u['rel_pb']=u.relative/u.nr*1e4
 u[['n','hit','pb','rel_pb']].to_csv(D/f'turn_{m}.csv')
 print(u[['n','hit','pb','rel_pb']].round(3).loc[-1])
