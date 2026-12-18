from common154 import *
x=rd(Z/'decisions.csv')
for m in M:
    p=rd(Z/('paths_'+m+'.csv'));v=rd(Z/('nav_'+m+'.csv'));s=rd(Z/'schedule.csv');y=rd(Z/'balance.csv')
    g=x[x.m==m]
    for r in ['guard','free']:
        b=p[p.rule==r];w=y[(y.m==m)&(y.rule==r)].w
        assert np.isclose(w.sum(),1) and np.isclose(w@b.invested.values[1:],b.invested.iloc[0])
        assert np.isclose((100*(v[r]/v[r].cummax()-1)).min(),b.dd.iloc[0])
        assert np.isclose(b.missed.iloc[0],100*sum(max(0,-(t.half if t[r]==.5 else t.veto)) for _,t in g[g[r]>0].iterrows()))
        a=s[(s.m==m)&(s.rule==r)]
        assert not a.duplicated(['path','date']).any()
        assert a.groupby('path').size().nunique()==1
        assert np.max(abs(a.assign(x=a.weight*a.fraction).groupby('path').x.sum()-b.removed.iloc[0]))<1e-8
    print(m,len(p),p.err.max())
