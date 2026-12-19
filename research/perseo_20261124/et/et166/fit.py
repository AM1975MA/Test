from build import *
models=dict(base=list(range(8)),levels=list(range(12)),change=list(range(8))+list(range(12,17)),full=list(range(17)))
def fit(m):
 past=[];logs=[];scores=[]
 for j in range(58):
  p=np.load(f'et165/{m}{j}.npz');q=np.load(D/f'{m}{j}.npz')
  x=np.concatenate([p['B'][:,:,:8],q['S']],axis=2).astype(float);y=p['yb']
  L,K=y.shape;day=np.arange(L)+int(p['first'])
  if j>=24:
   history=np.vstack(past);h=history[(history[:,0]+4<day[0])&np.isfinite(history[:,1])&(history[:,1]!=0)]
   assert h[:,0].max()+4<day[0]
   Y=(h[:,1]>0).astype(float);A=h[:,2:];mu=np.nanmean(A,axis=0);A=np.nan_to_num(A-mu)
   sd=A.std(0).clip(1e-8);A/=sd;X=np.nan_to_num((x-mu)/sd)
   z=[]
   for cols in models.values():
    a=A[:,cols];w=np.linalg.solve(a.T@a+.01*len(a)*np.eye(len(cols)),a.T@(Y-Y.mean()))
    z.append(X[:,:,cols]@w+Y.mean())
   scores.append(np.stack(z,axis=2).reshape(-1,len(z)))
   logs.append([j,len(h),int(h[:,0].max()+4),day[0],int(Y.sum())])
  past.append(np.column_stack([np.repeat(day,K),y.ravel(),x.reshape(-1,17)]))
 z=np.vstack(scores).astype('f')
 old=np.load(f'et165/pred_{m}_B.npy')[:,2]
 assert abs(z[:,0]-old).max()<1e-6
 np.save(D/f'pred_{m}.npy',z)
 pd.DataFrame(logs,columns='j n last start positive'.split()).to_csv(D/f'train_{m}.csv',index=False)
if __name__=='__main__':fit(sys.argv[1])
