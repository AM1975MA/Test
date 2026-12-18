import pandas as pd,numpy as np
from pathlib import Path
q=Path('et150')
r=pd.read_csv(q/'raw.csv');r['fp']=r.alerts-r.tp
def save(df,name):
    for k,i,j in [('precision','tp','alerts'),('pre3','early','alerts'),('confirmation','joint','alerts'),('coverage','caught','events'),('ahead_rate','ahead','events')]:df[k]=df[i]/df[j]
    df.to_csv(q/(name+'.csv'),index=False,float_format='%.9g')
def group(keys):return r.groupby(keys,as_index=False).sum(numeric_only=True)
x=group(['since','m','model']);z=group(['since','model'])
save(x,'market');save(z,'pooled')
a=z[z.since==2024].set_index('model')
print(a.loc['full',['events','fp','caught']])
assert list(a.loc['full',['events','fp','caught']])==[166672,647564,89878]
assert a.loc['p30','fp']==81794
out=[]
for (period,m),v in x.groupby(['since','m']):
    base=v[v.model=='p30'].iloc[0];target=base.caught
    cols=list(x.columns[3:13])
    out.append([period,m,'p30','p30','p30',1,*base[cols]])
    for n in ['pause','lead','confirm','filter']:
        u=v[v.model.str.startswith(n)].sort_values('caught')
        if u.caught.max()<target:continue
        hi=u[u.caught>=target].iloc[0]
        lo=u[u.caught<target]
        low=lo.iloc[-1] if len(lo) else hi.copy()
        if not len(lo):low[cols]=0;low['events']=base.events;low['model']='none'
        w=(target-low.caught)/(hi.caught-low.caught)
        out.append([period,m,n,low.model,hi.model,w,*(low[cols]*(1-w)+hi[cols]*w)])
h=pd.DataFrame(out,columns=['since','m','policy','low','high','weight']+cols)
save(h,'matched')
print(a.loc['all':'zz'].loc[['all','full','onset','early','joint','gate','pause10','lead10','confirm10','filter10','p30']].round(4).to_string())
print(h.groupby(['since','policy'])[['caught','fp','ahead','joint','alerts']].sum().round().to_string())
print(pd.read_csv(q/'transition.csv').groupby('tag').sum(numeric_only=True))
