from fit import *
from scipy.linalg import lstsq
pred=read('pred.csv.gz');a=read('audit.csv.gz');g=read('gates.csv')
assert (a.end<a.cut).all() and (a.endv.dropna()<a.loc[a.endv.notna(),'cut']).all()
o=a[a.month>='2024']
assert (o.groupby(['area','ix','fit']).size()==34).all()
assert np.array_equal(o['lambda'].values,pen[o[['mse0','mse1','mse2','mse3']].values.argmin(1)])
assert (o[o.fit.str.startswith(('B','T','W','F','H'))].adjacent==0).all()
assert (o[o.fit.str.startswith(('T','Q'))].groupby(['area','ix','month']).n.nunique()==1).all()
checks=[]
for ar,ix in product(areas,['all','ex']):
 data=read(ar+'_data.csv.gz');d=data[data['index']==ix].reset_index(drop=True)
 z=pred[(pred.area==ar)&(pred['index']==ix)]
 x=d['m1 m5 m10 m20 mvol mb5 mb20'.split()].values
 t=d.t.values;w=d.weekly.values==1;mo=d.date.str[:7].values;y=d.M2.values
 ok=np.isfinite(y)&(y!=0)
 # Independent augmented least squares with an unpenalised intercept, on both nested paths.
 for fit,mask in [('D',t>=0),('W',w)]:
  scores=np.full((len(d),4),np.nan);pp=[]
  for m in sorted(set(mo[mo>='2022'])):
   now=mo==m;tr=ok&mask&(t<t[now][0]-2)
   Z=(x-x[tr].mean(0))/x[tr].std(0)
   Z=np.c_[np.ones(len(t)),Z]
   for j,lam in enumerate(pen):
    rows=np.column_stack([np.zeros(7),np.eye(7)*np.sqrt(lam*tr.sum())])
    b=lstsq(np.vstack([Z[tr],rows]),np.r_[y[tr],np.zeros(7)])[0]
    scores[now,j]=Z[now]@b
   if m>='2024':
    v=tr&(mo>='2022');j=np.argmin(((scores[v]-y[v,None])**2).sum(0))
    res=np.sort(y[v]-scores[v,j]);pp.extend((len(res)-np.searchsorted(res,-scores[now,j],side='right'))/len(res))
  err=np.abs(pp-z[fit].values).max()
  assert err<1e-12
  checks.append([ar,ix,fit,len(pp),err])
 s=z[z.weekly==1].merge(d[['date','M2']]).dropna(subset=['M2'])
 assert len(s)==147
 loss=lambda k:((s[k].values-(s.M2.values>0))**2).mean()
 calc=[loss('D')-loss('W'),np.mean([loss('A%d_D'%i) for i in range(4)])-np.mean([loss('B%d_D'%i) for i in range(2)]),np.mean([loss('B%d_D'%i) for i in range(2)])-np.mean([loss('F%d_D'%i) for i in range(5)]),np.mean([loss('F%d_D'%i) for i in range(5)])-loss('WDD'),loss('D')-loss('DWD')]
 if ix=='all' or ar=='TR':assert np.max(np.abs(calc-g[ar if ix=='all' else 'TR_ex'].values))<1e-12
pd.DataFrame(checks,columns=['area','ix','fit','n','max_error']).to_csv('checks.csv',index=False)
print(checks)
