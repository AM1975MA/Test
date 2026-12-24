from fit import *
# Exploratory calendar control. One row per completed Mon-Fri week for each fit.
a=read('audit.csv.gz');p=read('pred.csv.gz')
shifts=[];var=[];probs=[]
for ar,ix in product(areas,['all','ex']):
 data=read(ar+'_data.csv.gz');d=data[data['index']==ix].reset_index(drop=True)
 z=p[(p.area==ar)&(p['index']==ix)]
 x=d['m1 m5 m10 m20 mvol mb5 mb20'.split()].values
 t=d.t.values;w=d.weekly.values==1;mo=d.date.str[:7].values;y=d.M2.values
 ok=np.isfinite(y)&(y!=0);days=d.day.values
 frame=d.assign(week=pd.to_datetime(d.date).dt.to_period('W-FRI'))
 ii=np.array([v.index.values for _,v in frame.groupby('week') if len(v)==5 and np.array_equal(v.day.values,np.arange(5))])
 assert np.all(w[ii[:,-1]])
 S=np.full((len(t),5,4),np.nan)
 path=a[(a.area==ar)&(a.ix==ix)&(a.fit=='D')].set_index('month')['lambda']
 for m in np.unique(mo[mo>='2022']):
  now=mo==m;tr=ok&(t+2<t[now].min());rows=ii[tr[ii].all(1)]
  for h,idx in enumerate(rows.T):
   assert np.diff(idx).min()>=2
   X=(x-x[idx].mean(0))/x[idx].std(0);Z=X[idx]
   mu=y[idx].mean()
   for j,lam in enumerate(pen):
    S[now,h,j]=mu+X[now]@np.linalg.solve(Z.T@Z+np.eye(7)*len(idx)*lam,Z.T@(y[idx]-mu))
  if m<'2024':continue
  j=list(pen).index(path[m]);v=tr&(mo>='2022')
  for i in np.flatnonzero(now&w):
   prob=(S[i,:,j]+y[v,None]-S[v,:,j]>0).mean(0)
   probs.append([ar,ix,d.date[i],len(rows),*prob])
q=pd.DataFrame(probs,columns='area ix date ntrain mon tue wed thu fri'.split());q.to_csv('extra_locked.csv',index=False)
for ar,ix in product(areas,['all','ex']):
 d=read(ar+'_data.csv.gz');d=d[d['index']==ix]
 z=p[(p.area==ar)&(p['index']==ix)&(p.weekly==1)].merge(d[['date','M2']]).dropna(subset=['M2'])
 r=q[(q.area==ar)&(q.ix==ix)].merge(z[['date','M2','mb5']])
 for group,mask in [('all',np.ones(len(r),bool)),('low',r.mb5.round(12).values<=.5)]:
  u=r[mask];y=(u.M2.values>0).astype(float)
  for k in 'mon tue wed thu fri'.split():
   pr=u[k].values;c=pr>=.5
   shifts.append([ar,ix,group,k,len(u),u.ntrain.mean(),((pr-y)**2).mean(),(c[y==1].mean()+1-c[y==0].mean())/2])
  for k,n in [('A',4),('B',2),('F',5)]:
   P=z.loc[mask,[k+str(j)+'_D' for j in range(n)]].values
   meanloss=((P.mean(1)-y)**2).mean();spread=P.var(1).mean();total=((P-y[:,None])**2).mean()
   assert abs(meanloss+spread-total)<1e-12
   var.append([ar,ix,group,k,total,meanloss,spread])
pd.DataFrame(shifts,columns='area ix group train n ntrain brier BA'.split()).to_csv('weekdays.csv',index=False)
pd.DataFrame(var,columns='area ix group step mean_loss loss_mean variance'.split()).to_csv('variance.csv',index=False)
# Brier(D)-Brier(W) by change in squared bias, variance and covariance
decomp=[]
for ar,ix in product(areas,['all','ex']):
 d=read(ar+'_data.csv.gz');d=d[d['index']==ix]
 z=p[(p.area==ar)&(p['index']==ix)].merge(d[['date','M2']]).dropna(subset=['M2'])
 for nm,mask in [('all',z.weekly==1),('other',z.weekly==0),('low',(z.weekly==1)&(z.mb5.round(12)<=.5))]:
  zz=z[mask];y=(zz.M2.values>0).astype(float)
  for k in ['D','W','WDD','DWD']:
   pr=zz[k].values;cov=np.mean((pr-pr.mean())*(y-y.mean()))
   v=pr.var();b=(pr.mean()-y.mean())**2
   assert abs(np.mean((pr-y)**2)-(v+b+y.var()-2*cov))<1e-12
   decomp.append([ar,ix,nm,k,b,v,2*cov,pr[y==1].mean(),pr[y==0].mean()])
pd.DataFrame(decomp,columns='area ix group model bias2 variance twice_cov p_up p_down'.split()).to_csv('separation.csv',index=False)
