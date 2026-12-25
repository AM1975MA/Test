"""Verifica TR alternativa. Fit da matrice impilata e valutazione diretta dei pesi di tutte le coppie primarie."""
from selezione import *
fit=pd.read_csv(P/'fit.csv').set_index('piano')
z=np.load(P/'scelte.npz');pairs=z['pairs']
past=[];audit=[];piani=pd.read_csv(P/'rischio.csv.gz')
piani=piani[piani.gestione=='P'].set_index(['data','paniere','modello']).sort_index()
for i,h in enumerate(hs):
 if date(h) in fit.index:
  train=[q for q in past if q[0]+21<=h-5]
  A=np.vstack([q[1] for q in train]);Y=np.concatenate([q[2] for q in train])
  row=fit.loc[date(h)]
  assert len(train)==row.gruppi and row.fine_fit==date(train[-1][0]+21)
  err=0
  for k,t in enumerate(lam):
   b=np.linalg.lstsq(np.vstack([A,np.eye(9)*np.sqrt(t*len(train))]),np.r_[Y,np.zeros(9)],rcond=None)[0]
   err=max(err,np.abs(b-row.iloc[5+k*9:5+(k+1)*9].values.astype(float)).max())
  assert err<1e-10
  delta=None
  if i>=27:
   pairs0=pairs[i-27].copy();pairs0[models.index('F'),:,1]=pairs0[0,:,0]
   dat=piani.loc[date(h)].reindex(pd.MultiIndex.from_product([ids,models]))
   returns=np.diff(x[h-64:h],axis=0)[:,pairs0.transpose(1,0,2).reshape(-1,2)]
   assert np.array_equal(dat[['a','b']].values,pairs0.transpose(1,0,2).reshape(-1,2))
   raw=np.nanstd(returns.mean(-1),axis=0,ddof=1)*np.sqrt(252)
   exp=np.minimum(.2,raw.reshape(len(ids),len(models)).min(1))
   sigma=np.nanstd((returns*dat[['w1','w2']].values).sum(-1),axis=0,ddof=1)*np.sqrt(252)
   delta=abs(sigma.reshape(len(ids),len(models))-exp[:,None]).max()
   assert delta<1e-10
  audit.append([date(h),len(train),err,delta])
 ok,B,_=feature(x[h-127:h])
 if h+21<=end:
  y=x[h+21]-x[h];g=ok&np.isfinite(y)
  if g.sum()>10:past.append((h,(B[g]-B[g].mean(0))/np.sqrt(g.sum()),rank(y[g])/np.sqrt(g.sum())))
u=pd.DataFrame(audit,columns=['piano','gruppi','errore_beta','errore_sigma']);print(u.max());u.to_csv(P/'verifica_TR.csv',index=False)
