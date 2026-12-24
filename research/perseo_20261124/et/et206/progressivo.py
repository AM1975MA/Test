"""Scelta annuale comune con soglie del piano. Si cambiano istruzioni, non rendimenti."""
from simula import *
from inspect import getsource
areas=['USA','EU','TR','P']
history={}
for a in areas:
 for s in (['base','congiunto'] if a=='P' else ['base']):
  z=[np.load(V/f'{a}_C_{b}_{s}.npz') for b in grid]
  history[a,s]=(pd.DatetimeIndex(z[0]['date']),np.array([k['nav'] for k in z]))
def qualify(year):
 permitted=np.ones(len(grid),bool)
 for (a,s),(dates,nav) in history.items():
  sub=nav[:,dates.year<year];val=sub[:,-1];dd=np.max(1-sub/np.maximum.accumulate(sub,axis=1),axis=1)
  if s=='base':
   permitted&=dd<=dd[0]+.01+1e-12
   if a=='P':score,risk=val,dd
  else:permitted&=val>=val[0]-1e-8
 order=np.lexsort((risk,-score))
 best=next(i for i in order if permitted[i])
 return list(grid)[best],list(grid)[order[0]],permitted.sum()
choice={y:(qualify(y) if y>=2022 else ('UNICA','UNICA',1)) for y in range(2020,2027)}
pd.DataFrame.from_dict(choice,orient='index',columns=['scelta','massimo','ammessi']).rename_axis('anno').to_csv(R/'scelte.csv')
print(choice,qualify(2027))
code=getsource(account).split(' for tag in (')[0]+'''
 tag='C'
 brake=np.load(T/tag/f'dist_{m}.npy')
 r,ix,qs=next(signal(m,tag))
 schedule=np.isin(np.arange(n),ix).astype('u1')
 wargs=[np.zeros_like(u) for u in (*qs['U'],brake)]
 for y,(model,_,_) in choice.items():
  b,s,o=grid[model];ids,w,mode,alert=qs[b];sel=day.year==y
  for x,t in zip(wargs,(ids,w,mode,alert if o else zero,brake if s else .055)):
   x[sel]=t[sel] if not np.isscalar(t) else t
 for scenario in range(4):sim('C','WF',scenario,0,wargs)
'''
exec(code)
for a in areas:
 account('TR' if a=='P' else a,'P' if a=='P' else 'Q');gc.collect()
pd.DataFrame(rows).to_csv(R/'wf.csv',index=False)
