from build import *
rng=np.random.default_rng(1164)
s=[]
for m in ['USA','EU','TR']:
 r=pd.read_csv(D/f'daily_{m}.csv.gz')
 rows=[];cal=pd.read_csv(D/f'calendar_{m}.csv')
 days,names,*_=prices(m)
 for j in range(24,58):
  p=np.load(D/f'{m}{j}.npz');ii=p['tick'][:cal.n[j]]
  rows.append(pd.DataFrame(dict(j=j,first=days[p['day'][0]],n_days=cal.days[j],ticker=names[ii])))
 pd.concat(rows).to_csv(D/f'order_{m}.csv.gz',index=False,compression={'method':'gzip','mtime':0})
 idx=((rng.integers(0,34,(2000,12,1))+np.arange(3))%34).reshape(2000,-1)[:,:34]
 for model in ['raw','all']:
  x=r[r.model==model].copy()
  for part,h in [('renewal',x[x.a==0]),('daily',x)]:
   col=['restup','restdown','resttp','resttn','totalup','totaldown','totaltp','totaltn']
   b=h.groupby('j')[col].sum().values
   def ba(x):return 50*(x[...,2]/x[...,0]+x[...,3]/x[...,1])
   z=b[idx].sum(1)
   lo,hi=np.quantile(ba(z),[.025,.975])
   s.append([m,model,part,len(h),h.total.mean(),10000*(h.top-h.avg).mean(),ba(b.sum(0)[4:]),ba(b.sum(0)),lo,hi])
pd.DataFrame(s,columns='market model part days IC lift sign rest lo_rest hi_rest'.split()).to_csv(D/'extra.csv',index=False)
