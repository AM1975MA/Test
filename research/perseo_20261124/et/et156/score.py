from pathlib import Path
import pandas as pd,numpy as np
from scipy.stats import kendalltau,rankdata
D=Path('et156')
g=pd.read_csv(D/'scores.csv.gz',float_precision='round_trip').dropna(subset=['ret'])
def auc(y,x):
    n=y.sum();l=len(y)-n
    return (rankdata(x)[y].sum()-n*(n+1)/2)/(n*l) if n*l else np.nan
def diff(x):
    v=np.unique(x,return_counts=True)[1]
    return (len(x)*(len(x)-1)-v@(v-1))//2
def concord(y,x):
    n=diff(y);q=diff(x)
    if n==0:return np.nan
    if not q:return .5
    return .5+.5*kendalltau(x,y).statistic*np.sqrt(q/n)
metrics=[];pairs=[];holders=[]
keys=['m','scope','date']
models=['freq','local','Z','P','M','G','H','CAL']
for (m,s,d),t in g.groupby(keys):
    scores={}
    for target,a in t.groupby('target'):
        y=a.y.values.astype(bool)
        for k in models:
            x=a[k].values
            metrics.append([m,s,d,target,k,len(y),y.mean(),x.mean(),np.mean((y-x)**2),auc(y,x),np.mean((x>.5)==y)])
            if k not in ('freq','local'):
                scores[target+k]=-x
        if target=='A':b=a
        else:assert np.array_equal(a.ticker.values,b.ticker.values)
    r=b.ret.values
    scores.update(ridge=b.ridge.values,R=-b.R.values,ORIG=-b.ORIG.values,mom=b.r63.values)
    for k,x in scores.items():
        valid=np.isfinite(x)
        n=diff(r[valid])
        pairs.append([m,s,d,k,n,concord(r[valid],x[valid])])
    if s=='UNICA' and len(r)==2 and r[0]!=r[1]:
        holders.append([m,d,*b.ticker.values,*r,bool((r[0]<0)==(r[1]<0)),*[concord(r,x) if np.isfinite(x).all() else np.nan for x in scores.values()]])
pd.DataFrame(holders,columns=['m','date','ticker1','ticker2','r1','r2','same',*scores]).to_csv(D/'holders.csv',index=False)
a=pd.DataFrame(metrics,columns=keys+['target','model','n','actual','forecast','brier','auc','acc'])
b=pd.DataFrame(pairs,columns=keys+['model','pairs','correct'])
a.to_csv(D/'monthly.csv',index=False);b.to_csv(D/'comparisons.csv',index=False)
rng=np.random.default_rng(156)
def interval(v,alpha=.05):
    n=len(v);ix=((rng.integers(n,size=(5000,(n+2)//3,1))+np.arange(3))%n).reshape(5000,-1)[:,:n]
    return np.nanquantile(np.nanmean(v[ix],axis=1),[alpha/2,1-alpha/2])
res=[]
for (m,s,y),t in a.groupby(['m','scope','target']):
    u=t.pivot(index='date',columns='model',values='brier')
    for k,h in t.groupby('model'):
        vals=[m,s,y,k,h.n.sum(),len(h),h.auc.count(),*h[['actual','forecast','brier','auc','acc']].mean()]
        for ref in ['freq','Z','P']:
            v=(u[k]-u[ref]).values
            vals.extend([v.mean(),*interval(v,.05/6 if ref!='P' and y=='A' and s=='R10' and k=='CAL' else .05)])
        res.append(vals)
pd.DataFrame(res,columns='m scope target model n dates mixed actual forecast brier auc acc df lf hf dz lz hz dp lp hp'.split()).to_csv(D/'scores.csv',index=False)
out=[]
for (m,s),t in b.groupby(['m','scope']):
    u=t.pivot(index='date',columns='model',values='correct')
    for k,h in t.groupby('model'):
        x=u[k].dropna();v=(x-u.ORIG).dropna().values
        out.append([m,s,k,h.pairs.sum(),len(x),x.mean(),v.mean(),*interval(v)])
pd.DataFrame(out,columns='m scope model pairs dates correct deltaO lo hi'.split()).to_csv(D/'pairs.csv',index=False)
a.assign(year=a.date.str[:4]).groupby(['m','scope','target','year','model'])[['brier','auc','acc']].mean().to_csv(D/'annual.csv')
