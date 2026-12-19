import pandas as pd,numpy as np
from pathlib import Path
D=Path('et160')
t=pd.read_csv(D/'pred.csv.gz',float_precision='round_trip')
rows=[]
for (m,date),b in t[t.date<'2026-10'].groupby(['market','date']):
 for k in ['L','5']:
    top=b.nlargest(int(np.ceil(len(b)/10)),'H'+k)
    for count in (5,10,20):
        groups=np.ceil(b.vol.rank(pct=True)*count)
        u=b[b.A.notna()&b.vol.notna()]
        s=top[top.A.notna()&top.vol.notna()]
        fields=['A','F','late']
        ref=u.groupby(groups)[fields].mean().loc[groups[s.index]].mean()
        rows.append([m,date,k,count,len(top),top.A.count(),len(s),*(s[fields].mean()-ref)])
r=pd.DataFrame(rows,columns='m date model bins chosen observed known A F late'.split())
r.to_csv(D/'known_vol.csv',index=False,float_format='%.10g')
print(r.groupby(['m','model','bins'])[['A','F','late']].mean().round(5))
print(r.query('bins==10').groupby(['m','model'])[['chosen','observed','known']].sum())
u=pd.read_csv(D/'months.csv').query("window=='main'")
z=[];info=[]
for (m,k),g in u.groupby(['m','model']):
 for v in ['A','F','late']:
    z.append((g[v]-g[v+'_adj']).values);info.append([m,k,v])
z=np.stack(z,axis=1)
assert z.shape==(33,81)
ix=((np.random.default_rng(160).integers(33,size=(5000,11,1))+np.arange(3))%33).reshape(5000,33)
b=np.stack([np.bincount(i,minlength=33) for i in ix])@z/33
sd=b.std(axis=0);crit=np.quantile((abs(b-z.mean(axis=0))/sd).max(axis=1),.95)
df=pd.DataFrame(info,columns=['m','model','metric'])
df['delta']=z.mean(0);df['lo']=df.delta-crit*sd;df['hi']=df.delta+crit*sd
print(df[(df.lo>0)|(df.hi<0)])
df.to_csv(D/'joint.csv',index=False,float_format='%.10g')
