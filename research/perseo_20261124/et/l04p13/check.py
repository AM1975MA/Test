from run import *
from collections import Counter
import hashlib
rows=[]
for area in ['TR','USA','EU']:
 a=np.load('pannelli/'+area+'.npz'); dates=pd.DatetimeIndex(a['dates'])
 C,O,V=a['close'],a['open'],a['volume'];ok=(C>0)&(V>0)&np.isfinite(C)&np.isfinite(V)
 r=np.diff(np.log(np.where(ok,C,np.nan)),axis=0,prepend=np.nan)
 r[np.abs(r)>.35]=np.nan
 z=pd.read_csv(root/(area+'_samples.csv.gz'))
 z=z[z.date>='2024'].copy()
 lookup=dict(zip(a['names'],range(len(a['names']))))
 checked=0
 for end,df in z.groupby('fit_end'):
  win=r[end-125:end+1];i=np.where(np.isfinite(win).sum(0)>=110)[0];v=win[:,i];v=np.nan_to_num(v-np.nanmean(v,axis=0));sd=np.linalg.norm(v,axis=0);i=i[sd>1e-8];v=v[:,sd>1e-8]/sd[sd>1e-8]
  tree=linkage(squareform(1-np.clip(v.T@v,-1,1),checks=False),method='complete')
  f=fcluster(tree,.005,criterion='distance'); fam=dict(zip(i,f))
  for row in df.itertuples():
   L=[lookup[x] for x in row.lead_ids.split(';')];T=[lookup[x] for x in row.target_ids.split(';')]
   assert len(set(fam[x] for x in L))==1 and fam[L[0]] not in [fam[x] for x in T]
   assert set(L)=={x for x in i[f==fam[L[0]]] if np.isfinite(r[row.t-29:row.t+1,x]).all()}
   cnt=Counter(fam[x] for x in T);wt=[1/cnt[fam[x]] for x in T]
   for h in H:
    y=getattr(row,'y'+str(h));t=row.t
    if np.isfinite(y):
     assert abs(np.average(np.log(C[t+h,T]/O[t+1,T]),weights=wt)-y)<1e-11
     checked+=1
 print(area,len(z),'families checked,',checked,'returns recomputed')
 df=pd.read_csv(root/(area+'_locked.csv.gz'));assert len(df)==len(z)*10
 for (h,tar),u in df[df.valid].groupby(['h','target']):
  y=(u.outcome>0).astype(float);g=u.date
  mean=lambda x:x.groupby(g).transform('mean')
  tab=[]
  for p in (u.raw,u.temporal):
   e=p-y;tab.append(np.array([q.groupby(g).mean().mean() for q in (e**2,mean(e)**2,(e-mean(e))**2)]))
  gain,common,cross=tab[0]-tab[1];assert abs(gain-common-cross)<1e-12
  b=pd.read_csv(root/'bands.csv');k=b[(b.area==area)&(b.h==h)&(b.target==tar)&(b.comparison=='gain')]
  assert np.allclose(k.delta,gain)
  rows.append([area,h,tar,len(u),int((u.temporal<.5).sum()),int((y==0).sum()),int(((y==0)&(u.temporal<.5)).sum()),gain,common,cross])
pd.DataFrame(rows,columns='area h target observations predicted_down actual_down correct_down delta weekly_mean within_week'.split()).to_csv(root/'breakdown.csv',index=False)
