from make import *
variants=dict(strength=[0,1],accel=[0,1,2],breadth=list(range(8)),pc1=[8,9],pc3=[10,11],full=list(range(12)))
def fit(m):
 for part in 'BI':
  S=np.zeros((26,26));prev=None;out=[];records=[]
  for j in range(58):
   p=np.load(D/f'{m}{j}.npz');x=p[part].astype(float);y=p['y'+part.lower()]
   L,N=y.shape;day=np.repeat(np.arange(L)+int(p['first']),N)
   if prev is not None:
    a,b,c=prev
    mature=(a+4<day[0])&np.isfinite(c)&(c!=0)
    z=np.column_stack([np.ones(mature.sum()),np.nan_to_num(b[mature]),np.isfinite(b[mature]),c[mature]>0])
    S+=z.T@z
    last=max(a[mature])+4;assert last<day[0]
    prev=tuple(r[a+4>=day[0]] for r in prev)
   if j>=24:
    n=S[0,0];mu=S[0,1:13]/S[0,13:25].clip(1)
    T=np.vstack([np.zeros((1,12)),np.eye(12),-np.diag(mu)])
    cov=T.T@S[:25,:25]@T/n;std=np.sqrt(np.maximum(np.diag(cov),1e-16))
    X=np.nan_to_num((x-mu)/std)
    rhs=T.T@S[:25,25]/n/std
    pred=[]
    for name,k in variants.items():
     C=(cov/np.outer(std,std))[np.ix_(k,k)]
     w=np.linalg.solve(C+.01*np.eye(len(k)),rhs[k])
     pred.append(X[:,:,k]@w+S[0,25]/n)
    out.append(np.stack(pred,axis=2).reshape(-1,len(variants)))
    records.append([j,n,last,day[0],N*L])
   new=day,x.reshape(-1,12),y.ravel()
   prev=new if prev is None else tuple(np.concatenate([a,b]) for a,b in zip(prev,new))
  np.save(D/f'pred_{m}_{part}.npy',np.vstack(out).astype('f'))
  pd.DataFrame(records,columns='j training last_label first predictions'.split()).to_csv(D/f'fit_{m}_{part}.csv',index=False)
if __name__=='__main__':fit(sys.argv[1])
