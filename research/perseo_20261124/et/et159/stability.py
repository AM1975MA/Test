import pandas as pd,numpy as np
from pathlib import Path
D=Path('et159')
x=pd.read_csv(D/'months.csv').query("window=='main'")
rows=[]
for m,g in x.groupby('m'):
 for metric in ['A','F','late']:
    v=g.pivot(index='date',columns='model',values=metric)
    for k in v.columns.drop('all'):
        a=v[k]-v['all']
        yrs=a.groupby(a.index.str[:4]).mean()
        rows.append([m,metric,k,(a>0).sum(),a.mean(),a.median(),a.drop(a.idxmax()).mean(),*yrs])
u=pd.DataFrame(rows,columns='m metric model wins mean median omit_best y2024 y2025 y2026'.split())
u.to_csv(D/'stability.csv',index=False,float_format='%.9g')
# Sensitivity after inspecting the candidates. Joint maximum centered error for 135 descriptive contrasts.
rng=np.random.default_rng(159)
ix=((rng.integers(33,size=(5000,11,1))+np.arange(3))%33).reshape(5000,33)
z=[]
for m,g in x.groupby('m'):
 for metric in ['A','F','late']:
    v=g.pivot(index='date',columns='model',values=metric)
    for k in v.columns.drop('all'):z.append((v[k]-v['all']).values)
z=np.stack(z,axis=1)
assert z.shape==(33,135)
counts=np.array([np.bincount(i,minlength=33) for i in ix])
b=counts@z/33
sd=b.std(axis=0)
crit=np.quantile((abs(b-z.mean(axis=0))/sd).max(axis=1),.95)
assert np.allclose(z.mean(0),u['mean'])
u['lo_joint']=u['mean']-crit*sd
u['hi_joint']=u['mean']+crit*sd
u.to_csv(D/'stability.csv',index=False,float_format='%.9g')
