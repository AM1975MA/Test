from core import *
a=rd(Z/'history.csv');s=rd(Z/'schedule.csv');p=rd(Z/'pred.csv')
assert (a.prior<a.date).all() and (p['last']<p.date).all()
for m in M:
    h=a[a.m==m]
    for key,g in p[p.m==m].groupby('horizon'):
        y=h['end'+('' if key=='economic' else key)].dropna()
        assert all((y<t).sum()==n for t,n in zip(g.date,g.n))
    assert set(s[(s.m==m)&(s.path==0)].idx)==set(p[(p.m==m)&(p.veto==1)].idx)
    old=rd('et152/result.csv').query("m==@m and rule=='UNICA'").iloc[0]
    v=rd(Z/('paths_'+m+'.csv'));u=v.iloc[0]
    for k in ['cagr','dd','fp','valid','severe','fees','orders','stops']:
        assert np.isclose(u[k],old[k],atol=1e-7,rtol=0),(m,k)
    for k,g in v.groupby('rule'):
        nav=rd(Z/('nav_'+m+'.csv'))[k]
        assert abs(100*(nav/nav.cummax()-1).min()-g.iloc[0].dd)<1e-8
        if k!='UNICA':
            assert len(g)==129 and g.target.max()-g.target.min()<1e-10
    print(m,len(v),v.err.max())
