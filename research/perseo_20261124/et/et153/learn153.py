from core import *
from sklearn.linear_model import LogisticRegression
price=['vol','r5','r21','r63','draw'];signal=['mag','up','absent']
groups=dict(weight=['weight'],price=['weight']+price,signal=['weight']+signal,full=['weight']+price+signal)
def estimate(x,y,z):
    if len(np.unique(y))<2:return np.repeat((y.sum()+1)/(len(y)+2),len(z))
    mu=x.mean().fillna(0);sd=x.std(ddof=0).replace(0,1).fillna(1)
    def scale(u):return ((u.fillna(mu)-mu)/sd).clip(-4,4).values
    return LogisticRegression(C=.25,solver='newton-cholesky',max_iter=500,tol=1e-8).fit(scale(x),y).predict_proba(scale(z))[:,1]
def fit(m,g):
    rows=[];past=[]
    for date,z in g.groupby('date'):
        for n in ['']+list(map(str,H)):
            end='end'+n;h=g[g[end].notna()&(g[end].fillna('')<date)]
            if len(h)<12:continue
            assert h[end].max()<date and h.date.max()<date
            y=h.loss.values if n=='' else (h['g'+n].values<=-.04).astype(int)
            pred={k:estimate(h[cols],y,z[cols]) for k,cols in groups.items()}
            threshold=np.quantile(past,.75) if len(past)>=10 else np.nan
            if n=='':past.extend(pred['full'])
            for j,(idx,v) in enumerate(z.iterrows()):
                rows.append(dict(idx=idx,m=m,date=date,ticker=v.ticker,horizon=n or 'economic',n=len(h),last=h[end].max(),freq=(y.sum()+1)/(len(y)+2),**{k:x[j] for k,x in pred.items()},threshold=threshold if n=='' else np.nan,
                     veto=int(n=='' and v.plan and date>='2024' and j==np.argmax(pred['full']) and pred['full'][j]>threshold)))
    return pd.DataFrame(rows)
def schedule(g,s,seed):
    v=g[g.plan&(g.date>='2024')].copy()
    v['veto']=v.index.isin(s[s.veto==1].idx)
    v['w']=v.weight.round(8)
    v['pair']=v.groupby('date').w.transform(lambda x:','.join(map(str,sorted(x))))
    controls=[list(v[v.veto].index)];rng=np.random.default_rng(seed)
    for it in range(128):
        draw=[]
        for pair,p in v.groupby('pair'):
            w=list(p[p.veto].w);ds=rng.permutation(p.date.unique())[:len(w)]
            for d,x in zip(ds,w):draw.append(p[(p.date==d)&(p.w==x)].index[0])
        assert len(set(v.loc[draw].date))==len(draw) and np.isclose(v.loc[draw].weight.sum(),v[v.veto].weight.sum())
        controls.append(draw)
    return [[g.m.iloc[0],k,idx,v.loc[idx,'date'],v.loc[idx,'ticker'],v.loc[idx,'weight']] for k,ls in enumerate(controls) for idx in ls]
if __name__=='__main__':
    a=rd(Z/'history.csv');pred=[];controls=[]
    for i,m in enumerate(M):
        g=a[a.m==m];s=fit(m,g)
        assert s.groupby('horizon').n.apply(lambda n:n.is_monotonic_increasing).all()
        pred.append(s);controls+=schedule(g,s,15300+i)
        print(m,s.veto.sum(),flush=True)
    write(pd.concat(pred),'pred')
    write(pd.DataFrame(controls,columns='m path idx date ticker weight'.split()),'schedule')
