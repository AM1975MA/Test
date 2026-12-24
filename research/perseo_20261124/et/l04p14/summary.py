from build import *
from math import ceil
x=pd.read_csv(root/'baseline.csv'); out=[]
for (a,i,h),g in x.groupby(['area','index','h']):
 m=g.groupby(g.date.str[:7])[['flat_gain','freq_gain']].agg(['sum','count'])
 n=len(m)
 for L in [3,6]:
  rng=np.random.default_rng(1400+L)
  b=((rng.integers(0,n,(10000,ceil(n/L),1))+np.arange(L))%n).reshape(10000,-1)[:,:n]
  for col in ['flat_gain','freq_gain']:
   bs=m[col]['sum'].values[b].sum(1)/m[col]['count'].values[b].sum(1)
   out.append([a,i,h,L,col,g[col].mean(),*np.quantile(bs,[.005,.995])])
f=pd.DataFrame(out,columns='area index h block comparison delta lo hi'.split())
f.to_csv(root/'baseline_bands.csv',index=False)
print(f[(f.area=='TR')&(f.h==2)])
b=pd.read_csv(root/'basket.csv')
b['positive']=b.gain>0
q=b.groupby(['area','h','comparison']).agg(positive=('positive','sum'),count=('gain','count'),median=('gain','median'),minweeks=('weeks','min')).reset_index()
q.to_csv(root/'basket_summary.csv',index=False)
print(q[q.comparison=='D-S'])
print(q[q.h==2])
d=pd.read_csv(root/'bands.csv')
m=pd.read_csv(root/'metrics.csv')
gates=[]
for h in H:
 def get(a,k='D-S',i='all'):
  return d[(d.area==a)&(d['index']==i)&(d.h==h)&(d.comparison==k)]
 b=get('TR'); cols=m[(m.area=='TR')&(m['index']=='all')&(m.h==h)].set_index('model')
 gates.append([h,*list(b.lo>0),*[get('TR',k).delta.iloc[0]>0 for k in ['C-S','onlyM-S','onlyR-S']],*[cols.loc['S',k]>cols.loc['D',k] for k in ['BA','recall_down']],(b[['omit24','omit25','omit26']].values>0).all(),*[get(a).delta.iloc[0]>0 for a in ['USA','EU']],get('TR',i='ex').delta.iloc[0]>0])
g=pd.DataFrame(gates,columns='h band3 band6 C onlyM onlyR BA down omit USA EU external'.split())
g['passed']=g.iloc[:,1:].all(axis=1)
print(g.to_string(index=False))
g.to_csv(root/'gates.csv',index=False)
