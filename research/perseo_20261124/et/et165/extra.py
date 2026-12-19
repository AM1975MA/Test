from score import *
from sklearn.metrics import roc_auc_score
def diagnostic(m):
 records=[];history=[];valid=[];checks=[];shapes=[]
 for part in 'BI':
  pref=np.load(D/f'pred_{m}_{part}.npy');off=0;seen=[];allx=[]
  logs=pd.read_csv(D/f'fit_{m}_{part}.csv')
  daily=pd.read_csv(D/f'daily_{m}.csv.gz')
  for j in range(58):
   p=np.load(D/f'{m}{j}.npz');x=p[part].astype(float);y=p['y'+part.lower()]
   L,N=y.shape;day=np.arange(L)+int(p['first'])
   if j>=24:
    old=np.concatenate(seen)
    use=old[:,0]+4<day[0]
    row=logs.iloc[j-24];assert use.sum()==row.training and row.last_label<day[0]
    z=pref[off:off+L*N].reshape(L,N,-1);off+=L*N
    if j==24:
     X=np.vstack(allx)[use];mean=np.nanmean(X,0);X=np.where(np.isfinite(X),X,mean)
     std=X.std(0).clip(1e-8);X=(X-mean)/std
     yy=old[use,1]>0
     w=np.linalg.solve(X.T@X+len(X)*.01*np.eye(12),X.T@(yy-yy.mean()))
     err=np.max(abs(z[:,:,-1]-(np.nan_to_num((x-mean)/std)@w+yy.mean())))
     assert err<1e-6
    mask=(x[:,:,0]<=0)&(y!=0)&np.isfinite(y)
    group=p['g'] if part=='I' else np.zeros(N)
    gold=[]
    for k in np.unique(group):
     ix=(group==k)&mask[0]
     if len(np.unique(y[0,ix]>0))==2:gold.append(roc_auc_score(y[0,ix]>0,z[0,ix,-1]))
    a=daily.query("model=='full' and j==@j and t==0 and part==@part").auc.iloc[0]
    assert np.isclose(np.mean(gold) if gold else np.nan,a,equal_nan=True)
    checks.append([part,j,len(gold),use.sum(),err])
    if part=='B':
     # Additional diagnostic, single indicator with lagged strength and acceleration
     X=np.vstack(allx)[use];mu=np.nanmean(X,0);X=np.where(np.isfinite(X),X,mu)
     std=X.std(0).clip(1e-8);X=(X-mu)/std;resp=old[use,1]>0
     for feat in [None,3,4,5,6,7,8,9,10,11]:
      cols=[0,1,2]+([] if feat==None else [feat])
      A=X[:,cols];w=np.linalg.solve(A.T@A+len(A)*.01*np.eye(len(cols)),A.T@(resp-resp.mean()))
      pred=np.nan_to_num((x-mu)/std)[:,:,cols]@w+resp.mean()
      sc=auc(y,pred,np.arange(L)[:,None]+np.zeros((1,N),int),mask,L,1)
      records.append([m,j,'base' if feat is None else str(feat),np.nansum(sc),np.isfinite(sc).sum(),w[-1]])
   good=np.isfinite(y)&(y!=0)
   seen.append(np.column_stack([np.broadcast_to(day[:,None],y.shape)[good],y[good]]))
   if j<24 or part=='B':allx.append(x[good])
  assert off==len(pref)
 pd.DataFrame(checks,columns='part j valid_groups n first_fit_max_diff'.split()).to_csv(D/f'audit_{m}.csv',index=False)
 p=pd.DataFrame(records,columns='m j feature total n coef'.split())
 p.to_csv(D/f'ablation_{m}.csv',index=False)
 rng=np.random.default_rng(2165);ix=((rng.integers(0,34,(2000,12,1))+np.arange(3))%34).reshape(2000,-1)[:,:34]
 base=p[p.feature=='base'].total.to_numpy()
 for name,g in p.groupby('feature'):
  n=g.n.to_numpy();a=g.total.to_numpy();d=a-base
  lo,hi=np.quantile(d[ix].sum(1)/n[ix].sum(1),[.025,.975])
  print(m,name,round(a.sum()/n.sum(),4),np.round([lo,hi,g.coef.mean()],4))
if __name__=='__main__':diagnostic(sys.argv[1])
