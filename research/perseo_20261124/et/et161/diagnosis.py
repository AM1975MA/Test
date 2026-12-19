from pathlib import Path
import numpy as np,pandas as pd
D=Path('et161')
daily=pd.read_csv(D/'daily.csv.gz')
calendar=[];curve=[];summary=[]
rng=np.random.default_rng(1161)
for m in ['USA','EU','TR']:
 z=dict(np.load(D/(m+'.npz')))
 i=z['i'];day=z['day'];dates=day[i];main=dates<'2026-10'
 common=main&np.isfinite(z['R'][:,19])
 renew=day[np.unique(i[z['renew']&main])]
 b=daily[(daily.m==m)&(daily.date<'2026-10')&daily.model.isin([5,0])]
 for name,g in b.groupby(np.where(b.date.isin(renew),'renew','other')):
    for (model,seg),a in g.groupby(['model','segment']):
        calendar.append([m,name,model,seg,len(a),a.adj.mean(),a.raw.mean(),a.IC.mean()])
 days,g=np.unique(dates,return_inverse=True)
 n=len(days[days<'2026-10'])
 def count(a):return np.bincount(g,weights=a)
 def rank(v,method,ascending=True):return pd.Series(v).groupby(g).rank(method=method,ascending=ascending).to_numpy()
 known=np.isfinite(z['vol'])
 bins=np.nan_to_num(np.ceil(10*rank(z['vol'],'average')/np.maximum(count(known)[g],1))).astype(int)
 groups=g*11+bins
 p=z['p'][:,3]
 sel=(rank(p,'first',False)<=np.ceil(np.bincount(g)[g]/10))&common
 idx=((rng.integers(n,size=(5000,(n+41)//42,1))+np.arange(42))%n).reshape(5000,-1)[:,:n]
 weights=np.array([np.bincount(r,minlength=n) for r in idx])
 for h in range(20):
    end=z['R'][:,h].astype(float)
    start=z['R'][:,h-1].astype(float) if h else 0
    inc=(1+end)/(1+start)-1
    def adj(r):
        means=np.bincount(groups,weights=np.where(common,r,0))/np.maximum(np.bincount(groups,weights=common),1)
        return (count(np.where(sel,r-means[groups],0))/np.maximum(count(sel),1))[:n]
    d=adj(inc);cum=adj(end)
    curve.append([m,h+1,d.mean(),cum.mean(),*np.quantile(weights@d/n,[.025,.975])])
 for j,k in enumerate(z['H']):
    y=z['y'][:,j if k else 3];q=z['p'][:,j]
    tp,tn,pos,neg=[count(common&v)[:n] for v in [(q>0)&(y>0),(q<=0)&(y<=0),y>0,y<=0]]
    boot=.5*((weights@tp)/(weights@pos)+(weights@tn)/(weights@neg))
    summary.append([m,k,*np.quantile(boot,[.025,.975])])
for name,rows,cols in [('calendar',calendar,'m group model segment days adj raw IC'),('curve',curve,'m day incremental cumulative lo hi'),('uncertainty',summary,'m model lo hi')]:
 pd.DataFrame(rows,columns=cols.split()).to_csv(D/(name+'.csv'),index=False,float_format='%.10g')
