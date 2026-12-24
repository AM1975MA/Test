from run import *
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score
PENS=[.01,.1,1.]
METHODS=['base','raw','temporal']
def fit(X,y,w,pen):
 w=w/w.sum();mu=w@X;sd=np.sqrt(w@((X-mu)**2)).clip(1e-8)
 Z=np.c_[np.ones(len(X)),(X-mu)/sd];reg=np.eye(Z.shape[1])*pen;reg[0,0]=0
 beta=np.linalg.solve((Z.T*w)@Z+reg,Z.T@(w*y))
 return mu,sd,beta
def pred(fit,X): 
 mu,sd,beta=fit;return np.clip(beta[0]+((X-mu)/sd)@beta[1:],0,1)
def weights(t):
 _,i,k=np.unique(t,return_inverse=True,return_counts=True)
 return 1/k[i]
def weighted_ba(y,p,w):
 return .5*(np.average(p[y]==True,weights=w[y])+np.average(p[~y]==False,weights=w[~y])) if y.any() and (~y).any() else np.nan
def perform(area):
 df=pd.read_csv(root/(area+'_samples.csv.gz'))
 xx=df[[f'x{i}' for i in range(21)]].to_numpy();assert np.isfinite(xx).all()
 t=df.t.to_numpy(); date=pd.to_datetime(df.date); months=date.dt.to_period('M').astype(str).to_numpy(); out=[];audit=[]
 for h in H:
  for target in ['y','res']:
   yv=df[target+str(h)].to_numpy(); y=yv>0;ok=np.isfinite(yv)&(yv!=0)
   end=df['last'+str(h)].to_numpy(); assert np.array_equal(end,t+h)
   scores=np.full((len(df),3,3),np.nan)
   for month in np.unique(months):
    if month<'2022-01':continue
    ix=np.flatnonzero(months==month);start=t[ix].min();train=(end<start)&ok
    if train.sum()<30: continue
    for j,k in enumerate([10,14,21]):
     for l,pen in enumerate(PENS):
      f=fit(xx[train,:k],y[train],weights(t[train]),pen)
      scores[ix,j,l]=pred(f,xx[ix,:k])
    if month<'2024-01':continue
    val=(end<start)&ok&np.isfinite(scores[:,0,0])
    assert val.any() and t[train].max()<start and end[train].max()<start and end[val].max()<start
    w=weights(t[val]); loss=np.average((scores[val]-y[val,None,None])**2,axis=0,weights=w)
    best=loss.argmin(1)
    z=df.iloc[ix][['area','date','t','cluster','n','families','nleaders','target_families','lead_ids','target_ids']].copy()
    z['h']=h;z['target']=target;z['outcome']=yv[ix];z['valid']=ok[ix]
    for j,method in enumerate(METHODS):z[method]=scores[ix,j,best[j]]
    out.append(z)
    audit.append([area,month,h,target,start,end[train].max(),end[val].max(),train.sum(),val.sum(),*np.array(PENS)[best]])
 pd.concat(out).to_csv(root/(area+'_locked.csv.gz'),index=False,compression={'method':'gzip','mtime':0},float_format='%.15g')
 pd.DataFrame(audit,columns='area month h target first_test last_train_end last_val_end train_n val_n pen_base pen_raw pen_temporal'.split()).to_csv(root/(area+'_audit.csv'),index=False)
 print(area,'locked',flush=True)
def score():
 metrics=[];bands=[];monthly=[];perm=[]
 for area in ['TR','USA','EU']:
  df=pd.read_csv(root/(area+'_locked.csv.gz'))
  for (h,target), z in df.groupby(['h','target']):
   total=len(z);z=z[z.valid].copy();y=(z.outcome>0).to_numpy();w=weights(z.t.to_numpy());ds=pd.to_datetime(z.date);m=ds.dt.to_period('M').astype(str).to_numpy()
   pp=z[METHODS].to_numpy();err=(pp-y[:,None])**2
   for j,method in enumerate(METHODS):
    p=pp[:,j];call=p>=.5
    metrics.append([area,h,target,method,total,len(z),z.date.nunique(),np.average(y,weights=w),np.average(err[:,j],weights=w),weighted_ba(y,call,w),np.average(call[y],weights=w[y]),np.average(~call[~y],weights=w[~y]),roc_auc_score(y,p,sample_weight=w)])
   # Date equal weights; aggregate by month with date counts. Bootstrap preserves paired time blocks.
   z['gain']=err[:,1]-err[:,2]; z['gainbase']=err[:,0]-err[:,2]
   z['rawbase']=err[:,0]-err[:,1]
   date=z.groupby('date')[['gain','gainbase','rawbase']].mean(); mm=date.groupby(pd.to_datetime(date.index).to_period('M')).agg(['sum','count'])
   cols=mm[('gain','sum')].to_numpy();cnt=mm[('gain','count')].to_numpy();n=len(cols);delta=cols.sum()/cnt.sum()
   for k in range(n):monthly.append([area,h,target,str(mm.index[k]),cols[k],cnt[k]])
   for comp in ['gain','gainbase','rawbase']:
    cols=mm[(comp,'sum')].to_numpy();delta=cols.sum()/cnt.sum()
    for L in [3,6]:
     rng=np.random.default_rng(814+L)
     idx=((rng.integers(0,n,size=(10000,ceil(n/L),1))+np.arange(L))%n).reshape(10000,-1)[:,:n]
     bs=cols[idx].sum(1)/cnt[idx].sum(1);lo,hi=np.quantile(bs,[.025/5,1-.025/5])
     omit=[cols[np.array(mm.index.year)!=yr].sum()/cnt[np.array(mm.index.year)!=yr].sum() for yr in [2024,2025,2026]]
     bands.append([area,h,target,comp,L,delta,lo,hi,*omit])
   delta=np.average(z.gain,weights=w)
   # Shuffle incremental predicted correction within date, preserving base and target.
   rng=np.random.default_rng(246); raw=pp[:,1];d=pp[:,2]-raw; ind=[np.flatnonzero(z.date.to_numpy()==day) for day in z.date.unique()]
   nul=[]
   for b in range(200):
    dd=d.copy()
    for ix in ind:dd[ix]=rng.permutation(d[ix])
    nul.append(np.average(err[:,1]-(np.clip(raw+dd,0,1)-y)**2,weights=w))
   perm.append([area,h,target,delta,np.mean(nul),np.quantile(nul,.95),(1+np.sum(np.array(nul)>=delta))/201])
 pd.DataFrame(metrics,columns='area h target model signals valid weeks up_frequency brier BA recall_up recall_down AUC'.split()).to_csv(root/'metrics.csv',index=False)
 pd.DataFrame(bands,columns='area h target comparison block delta lo hi omit24 omit25 omit26'.split()).to_csv(root/'bands.csv',index=False)
 pd.DataFrame(monthly,columns='area h target month gain_sum dates'.split()).to_csv(root/'monthly.csv',index=False)
 pd.DataFrame(perm,columns='area h target gain null_mean null95 nominal_p'.split()).to_csv(root/'permutation.csv',index=False)
if __name__=='__main__':
 for m in ['TR','USA','EU']:perform(m)
 import hashlib
 with open(root/'locked.sha256','w') as f:
  for x in sorted(root.glob('*_locked.csv.gz')):f.write(hashlib.sha256(x.read_bytes()).hexdigest()+'  '+str(x)+'\n')
