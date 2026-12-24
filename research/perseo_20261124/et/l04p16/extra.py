# Exploratory after reviewing the weekly low breadth result. No new parameter search.
import numpy as np,pandas as pd
from pathlib import Path
w=Path('p16');old=Path('p14')
z=pd.read_csv(w/'locked.csv.gz');rows=[]
for a in ['TR','USA','EU']:
 mk=pd.read_csv(old/(a+'_market.csv.gz'));gr=pd.read_csv(old/(a+'_locked.csv.gz'));pr=pd.read_csv(old/(a+'_market_locked.csv.gz'))
 for ix in ['all','ex']:
  m=mk[mk['index']==ix]
  g=gr[(gr['index']==ix)&(gr.h==2)&gr.Y.notna()&(gr.Y!=0)].copy()
  g['diff']=((g.Y>0)-g.pD)**2-((g.Y>0)-g.ponlyM)**2
  q=z[(z.area==a)&(z.ix==ix)&(z.cal=='W')&(z.model=='full')].copy()
  q=q.merge(pr[(pr['index']==ix)&(pr.h==2)][['date','pM']],on='date',validate='1:1')
  q['cut']=q.groupby(q.date.str[:7]).t.transform('min')
  q=q[q.M.notna()&(q.M!=0)].copy();q['gr']=q.date.map(g.groupby('date')['diff'].mean())
  def prior(r):
   train=m[(m.t+2<r.cut)&m.M2.notna()&(m.M2!=0)&((m.mb5>.5)==r.wide)]
   return (train.M2>0).mean()
  q['prior']=q.apply(prior,axis=1)
  for tag,v in [('all',q),('low',q[q.wide==0]),('high',q[q.wide==1])]:
   for method,p in [('exact',v.p),('legacy',v.pM),('drop',v.p[v.p!=.5]),('regime',v.prior)]:
    u=v.loc[p.index];y=(u.M>0).astype(float);up=p>=.5
    ba=(up[y==1].mean()+1-up[y==0].mean())/2
    gain=(y-u.prior)**2-(y-p)**2
    rows.append([a,ix,tag,method,len(y),int(y.sum()),int((up==y).sum()),int((up&(y==1)).sum()),int((~up&(y==0)).sum()),ba,gain.mean(),u.gr.mean()])
pd.DataFrame(rows,columns='area ix bucket method n rises correct tp tn BA vs_conditional group_gain'.split()).to_csv(w/'extra.csv',index=False)
