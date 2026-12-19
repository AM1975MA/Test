from build import *
models={'raw':np.arange(8),'ex_market':np.arange(8,16),'ex_broad':np.arange(16,24),'residual':np.arange(24,32),'all':np.arange(56)}
def fit(m):
 # Sufficient statistics with mean imputation recomputed at every cutoff.
 H=np.zeros((118,118));pending=None;log=[];pred=[]
 for j in range(58):
  p=np.load(D/f'{m}{j}.npz');day=p['day'];X=p['X'].astype(float);Y=p['Y']
  if pending is not None:
   a,b,c=pending
   good=(a+4<day.min())&np.isfinite(c[:,0])
   h=np.column_stack([np.ones(good.sum()),np.nan_to_num(b[good]),np.isfinite(b[good]),c[good]])
   H+=h.T@h
   pending=tuple(t[a+4>=day.min()] for t in pending)
   assert a[good].max()+4<day.min()
  if j>=24:
   n=H[0,0];assert n>0
   mu=H[0,1:57]/H[0,57:113].clip(1)
   C=np.vstack([np.zeros((1,56)),np.eye(56),-np.diag(mu)])
   cov=C.T@H[:113,:113]@C/n;std=np.sqrt(np.maximum(cov.diagonal(),1e-18))
   B=cov/np.outer(std,std);rhs=(C.T@H[:113,113:])/std[:,None]/n
   new=np.nan_to_num((X-mu)/std)
   coeff=[];P=[]
   for name,k in models.items():
    coef=np.linalg.solve(B[np.ix_(k,k)]+.01*np.eye(len(k)),rhs[k])
    P.append(new[:,k]@coef+H[0,113:]/n)
    coeff.append(coef)
   pred.append(np.stack(P,axis=1).astype('f'))
   log.append([j,int(n),day.min(),a[good].max()+4,len(X)])
   np.savez(D/f'fit{m}{j}.npz',coef=coeff[-1],mu=mu,std=std,mean=H[0,113:]/n)
  if pending is None:pending=day,X,Y
  else:pending=tuple(np.concatenate([t,z]) for t,z in zip(pending,(day,X,Y)))
 pd.DataFrame(log,columns=['j','n','first','last_mature','predictions']).to_csv(D/f'train_{m}.csv',index=False)
 np.save(D/f'pred_{m}.npy',np.concatenate(pred))
if __name__=='__main__':fit(sys.argv[1])
