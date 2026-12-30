from checks import *
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from threadpoolctl import threadpool_limits
FEATURES=['dm','dv','db','dl','ds','costlevel','dg','dr']
def build(w):
 alt=w[w.proposed].copy()
 vars=['asset','mom63','vol','beta','adv21','flex','group','within','total','mark','five','mark5','delay','markD','flag','early','cluster_id']
 ids=['period']+D
 inc=w[w.out][ids+vars].rename(columns={s:s+'0' for s in vars})
 a=alt.merge(inc,on=ids,validate='m:1',how='inner')
 assert not a.asset.eq(a.asset0).any() and not a.prior.any()
 for k,n in [('mom63','dm'),('vol','dv'),('beta','db'),('flex','ds'),('group','dg'),('within','dr')]:a[n]=a[k]-a[k+'0']
 a['dl']=np.log(a.adv21/a.adv210)
 a['costlevel']=a.flex+a.flex0
 a['gross_delta']=1000*(a.total-a.total0)
 for k,f,m,tot,mark in [('net',1,1,'total','mark'),('half',.5,1,'total','mark'),('x2',1,2,'total','mark'),('x3',1,3,'total','mark'),('first5',1,1,'five','mark5'),('lag',1,1,'delay','markD')]:
  a[k]=trade(a[tot+'0'],a[tot],a.flex0,a.flex,a[mark+'0'],a[mark],f,m)
 a['tail']=a.net-a.first5
 a['cash_net']=cashbuy(a.total,a.flex,a['mark'])
 a['cost_delta']=a.gross_delta-a.net
 a['cross']=a.cluster_id!=a.cluster_id0
 assert np.isfinite(a[FEATURES]).all().all()
 return a
def secov(xx,xy,c,inv):
 # Cluster score by decision date, Newey-West 3. No OOS return in variance.
 p=len(c)
 scores=xy[:,:p]-xx[:,:p,:p]@c
 scores-=scores.mean(0)
 S=scores.T@scores
 for j in [1,2,3]:
  u=scores[:-j].T@scores[j:]
  S+=(1-j/4)*(u+u.T)
 return inv@S@inv.T*len(xx)/(len(xx)-1)
def walk(z,check=True):
 a=z.sort_values(['sid','asset']).reset_index(drop=True).copy()
 assert a.H.nunique()==1
 h=int(a.H.iloc[0]);dates,idx=np.unique(a.sid,return_inverse=True)
 ids=np.arange(len(a));offset=ids-np.searchsorted(idx,idx)
 shape=(len(dates),int(offset.max()+1))
 x=np.zeros(shape+(len(FEATURES),));y=np.full(shape,np.nan);use=np.zeros(shape,bool)
 x[idx,offset]=a[FEATURES].to_numpy();y[idx,offset]=a.net
 use[idx,offset]=a.used
 xx,xy=moments(x,y,use)
 src=(xx[:,0,0]>.99)&np.array([s=='history' for s in a.period.to_numpy()[np.searchsorted(idx,np.arange(len(dates)))]] )
 ans=np.full((len(a),6),np.nan);log=[]
 for t,sid in enumerate(dates):
  samples=np.flatnonzero(src&(dates+1+h+h<sid))
  if len(samples)<20:continue
  assert np.diff(dates[samples]).min()>=h
  assert dates[samples[-1]]+1+h+h<sid
  j=ids[idx==t];q=x[t,:len(j)]
  X=xx[samples];Y=xy[samples]
  v=X.sum(0);w=Y.sum(0)
  for pos,k in enumerate([6,7,8]):
   c,inv=fit(v,w,k)
   pred=predict(q,c)
   u=np.column_stack([np.ones(len(j)),q[:,:k]])
   cov=secov(X,Y,c,inv)
   se=np.sqrt(np.clip(((u@cov)*u).sum(1),0,None))
   ans[j,pos]=pred;ans[j,pos+3]=se
   if check and (len(log)==0 or t==len(dates)-1 or t%50==0):
    mask=use[samples]&np.isfinite(y[samples]);values=x[samples][mask][:,:k]
    target=y[samples][mask];wt=(mask/np.maximum(mask.sum(1,keepdims=True),1))[mask]
    scaler=StandardScaler().fit(values,sample_weight=wt)
    fit0=Ridge(alpha=20.,solver='cholesky').fit(scaler.transform(values),target,sample_weight=wt)
    np.testing.assert_allclose(pred,fit0.predict(scaler.transform(q[:,:k])),atol=2.e-6,rtol=1.e-7)
  log.append(dict(sid=sid,date=a.date.iloc[j[0]],period=a.period.iloc[j[0]],first=dates[samples[0]],last=dates[samples[-1]],n_train=len(samples),last_label=dates[samples[-1]]+h+1,gap=sid-(dates[samples[-1]]+h+1)-1))
 a[['B','G','A','seB','seG','seA']]=ans
 a['M']=a.mom63;a['R']=a.mix_resid
 return a,pd.DataFrame(log)
def run():
 green()
 z=pd.read_parquet(P/'labels.parquet')
 prop=pd.read_parquet(P/'proposals.parquet')
 pd.testing.assert_frame_equal(prop,z[prop.columns])
 assert digest(P/'proposals.parquet')==(R/'proposals.sha256').read_text()[:64]
 t=build(z);scores=[];plan=[]
 for key,w in t.groupby(KEY,sort=True):
  a,b=walk(w);scores.append(a);plan.append(b.assign(**dict(zip(KEY,key))))
  print(key,len(a),len(b),flush=True)
 a=pd.concat(scores,ignore_index=True);b=pd.concat(plan,ignore_index=True)
 a.to_parquet(P/'pairs.parquet',index=False,compression='zstd')
 signals=['period']+E+['asset0','date','A','G','B','M','R','seA','seB','seG']
 a[signals].to_parquet(P/'predictions.parquet',index=False)
 b.to_csv(R/'folds.csv',index=False)
 (R/'frozen.txt').write_text(''.join(digest(f)+'  '+str(f)+'\n' for f in [P/'proposals.parquet',P/'predictions.parquet',R/'folds.csv',Path('panel.py'),Path('models.py')]))
if __name__=='__main__':run()
