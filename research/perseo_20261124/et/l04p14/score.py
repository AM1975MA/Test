from fit import *
from scipy.stats import rankdata
from sklearn.metrics import roc_auc_score
from functools import lru_cache
from math import ceil
@lru_cache(None)
def draws(n,L):
 rng=np.random.default_rng(1400+L)
 i=((rng.integers(0,n,(10000,ceil(n/L),1))+np.arange(L))%n).reshape(10000,-1)[:,:n]
 return np.stack([(i==j).sum(1) for j in range(n)],1).astype(float)
metrics=[];bands=[];monthly=[];opp=[];ranking=[]
def band(a,ix,h,dates,deltas):
 d=pd.DataFrame(deltas,index=pd.to_datetime(dates)).groupby(level=0).mean()
 m=d.groupby(d.index.to_period('M')); sums=m.sum();cnt=m.count()
 for col in d:
  for month in sums.index:monthly.append([a,ix,h,col,str(month),sums.loc[month,col],cnt.loc[month,col]])
 for L in (3,6):
  B=draws(len(cnt),L);boot=(B@sums.values)/(B@cnt.values)
  lo,hi=np.quantile(boot,[.005,.995],axis=0)
  for j,col in enumerate(d):
   bands.append([a,ix,h,col,L,d[col].mean(),lo[j],hi[j],*[d.loc[d.index.year!=yr,col].mean() for yr in (2024,2025,2026)]])
def evaluate(a,ix,h,z,yname,models):
 raw=len(z);z=z[np.isfinite(z[yname])&(z[yname]!=0)].copy()
 y=z[yname].to_numpy();b=y>0;w=weights(z.t.values);err={};mse={}
 for k in models:
  p=z['p'+k].values;call=p>=.5
  assert np.all((p>=0)&(p<=1))
  up=(w@(call&b))/(w@b);down=(w@(~call&~b))/(w@(~b))
  err[k]=(p-b)**2
  if k!='C':mse[k]=(y-z['f'+k].values)**2
  metrics.append([a,ix,h,yname,k,raw,len(z),z.date.nunique(),w@b,w@err[k],(up+down)/2,up,down,roc_auc_score(b,p,sample_weight=w),int((~b).sum()),int((~call).sum()),int((~call&~b).sum()),np.sqrt(w@mse[k]) if k!='C' else np.nan])
 win=models[0];de={k+'-'+win:err[k]-err[win] for k in models[1:]}
 de.update({'mse_'+k+'-'+win:mse[k]-mse[win] for k in models[1:] if k!='C'})
 band(a,ix,h,z.date,de)
 if yname=='Y':
  for sign in [1,-1]:
   u=z[(z.Y*sign>0)&(z.R*sign<0)]
   if len(u):
    ww=weights(u.t.values)
    opp.append([a,ix,h,sign,len(u),u.t.nunique(),*[ww@((u['p'+k].values>=.5)==(sign>0)) for k in ['D','S','C']],ww@((u.pR.values>=.5)==(sign<0))])
 if yname=='R':
  dd=[]
  for date,g in z.groupby('date'):
   if len(g)<3:continue
   Y=g.R.to_numpy();ranks=rankdata(Y)
   if ranks.std()==0:continue
   row={}
   for k in ['fR','r20','fD']:
    x=g[k].values;rk=rankdata(x);q=ceil(len(g)/5)
    row['ic_'+k]=np.corrcoef(rk,ranks)[0,1] if rk.std()>0 else 0
    row['spread_'+k]=Y[rk>len(g)-q].mean()-Y[rk<=q].mean() if rk.std()>0 and (rk>len(g)-q).any() and (rk<=q).any() else 0
   for k in ['ic_','spread_']:row[k+'gain']=row[k+'fR']-row[k+'r20']
   dd.append(dict(date=date,**row));ranking.append(dict(area=a,index=ix,h=h,date=date,n=len(g),**row))
  f=pd.DataFrame(dd);band(a,ix,h,f.date,{k:f[k].values for k in f if k!='date'})
for a in areas:
 zm=pd.read_csv(root/(a+'_market_locked.csv.gz'));z=pd.read_csv(root/(a+'_locked.csv.gz'))
 for (ix,h),u in zm.groupby(['index','h']):evaluate(a,ix,h,u,'M',['M','M0'])
 for (ix,h),u in z.groupby(['index','h']):
  evaluate(a,ix,h,u,'R',['R','R0'])
  evaluate(a,ix,h,u,'Y',['S','D','C','onlyM','onlyR','mean'])
pd.DataFrame(metrics,columns='area index h target model signals valid weeks up_frequency brier BA recall_up recall_down AUC downs called_down hit_down RMSE'.split()).to_csv(root/'metrics.csv',index=False)
pd.DataFrame(bands,columns='area index h comparison block delta lo hi omit24 omit25 omit26'.split()).to_csv(root/'bands.csv',index=False)
pd.DataFrame(monthly,columns='area index h comparison month total weeks'.split()).to_csv(root/'monthly.csv',index=False)
pd.DataFrame(opp,columns='area index h absolute_sign n weeks correct_D correct_S correct_C correct_R'.split()).to_csv(root/'opposite.csv',index=False)
pd.DataFrame(ranking).to_csv(root/'ranking.csv',index=False)
print('scored')
