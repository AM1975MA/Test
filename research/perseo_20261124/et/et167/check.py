from score import *
from sklearn.metrics import balanced_accuracy_score
def audit(m):
 u=pd.read_csv(D/f'accounts_{m}.csv')
 legs=pd.read_csv(D/f'legs_{m}.csv');paths=pd.read_csv(D/f'paths_{m}.csv.gz')
 comp=[]
 for k,h in legs.groupby('model'):
  full=h.assign(value=h.weight*(h.chosen-h.held-.003*(h.original!=h.selected)),missing=(h.original!=h.selected)&(h.held.isna()|h.chosen.isna())).groupby('date').agg({'missing':'sum','value':'sum'})
  v=paths[paths.model==k].copy()
  assert np.allclose(v[v.missing==0].net,full[full.missing==0].value)
  complete=v[v.missing==0]
  ci0=ci(np.nanmean(v.net.where(v.missing==0).values[bootstrap()],axis=1))
  comp.append([k,len(complete),complete.gross.mean()*1e4,complete.net.mean()*1e4,ci0[0]*1e4,ci0[1]*1e4])
 pd.DataFrame(comp,columns='model n gross net lo hi'.split()).to_csv(D/f'complete_{m}.csv',index=False)
 a=np.load(D/f'pred_{m}.npz');off=0;counts=[];past=[];target=[];diag=[];X0=[]
 for j,day,x,y,r,p,q in panels(m):
  good=np.isfinite(y)
  if j>=24:
   assert sum((t+4<day[0]).sum() for t in counts)==pd.read_csv(D/f'train_{m}.csv').iloc[j-24].training
   if j==24:
    ok=np.concatenate(counts)+4<day[0];A=np.vstack(X0)[ok];mu=np.nanmean(A,axis=0);A=np.nan_to_num(A-mu);sd=A.std(0).clip(1e-7);A/=sd
    Y=np.eye(3)[np.concatenate(target)[ok]]
    w=np.linalg.solve(A.T@A+np.eye(16)*len(A)*.01,A.T@(Y-Y.mean(0)))
    pred=np.nan_to_num((x[:,:,:16]-mu)/sd)@w+Y.mean(0)
    assert np.max(abs(a['score'][:y.size,3]-(pred[:,:,2]-pred[:,:,0]).ravel()))<1e-6
   for k in [1,3,5]:
    b=label(y[good]);score=a['score'][off:off+y.size,k][good.ravel()]
    dec=a['decision'][off:off+y.size,k][good.ravel()]
    diag.append([j,k,*[sum((b==l)&((score>0)==(l==2))) for l in [0,2]],sum(b==0),sum(b==2),np.sum(b==dec)])
   off+=y.size
  else:
   X0.append(x[good,:16]);target.append(label(y[good]))
  counts.append(np.broadcast_to(day[:,None],y.shape)[good])
 assert off==len(a['score'])
 df=pd.DataFrame(diag,columns='j k neg pos nneg npos correct'.split())
 df.to_csv(D/f'direction_{m}.csv',index=False)
 b=df.groupby('k').sum();print(m,((b.neg/b.nneg+b.pos/b.npos)*50).round(3).to_dict())
 print(pd.DataFrame(comp).iloc[[1,5]].round(2).to_string(index=False))
for m in ['USA','EU','TR']:audit(m)
