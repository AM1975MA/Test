from base import *
r=rd(Z/'results.csv');d=rd(Z/'decisions.csv')
rows=[]
for m in M:
    s=rd(Z/'schedule.csv').query('m==@m')
    g=rd(Z/('nav_'+m+'.csv')).set_index('date')
    tab=rd(Z/('paths_'+m+'.csv'))
    for rule in rules:
        a=s[s.rule==rule]
        assert a.path.nunique()==129
        assert a.groupby('path').apply(lambda z:tuple(sorted(zip(z.weight,z.fraction))),include_groups=False).nunique()==1
        for k in ['model','balanced']:
            x=r[(r.m==m)&(r.rule==rule)&(r['sample']==k)].iloc[0]
            assert abs(x.invested-tab[tab.rule==rule].invested.iloc[0])<1e-10
    for yr,z in g.pct_change().fillna(0).groupby(g.index.str[:4]):
        rows.append(dict(m=m,year=yr,**(100*((1+z).prod()-1)).to_dict()))
    if m!='EU':assert np.allclose(g.grad,g.halve)
save(pd.DataFrame(rows),'years')
t=d[d.grad>0].copy()
t['delta']=100*t.half.where(t.grad==.5,t.veto)
t['above']=t.ret>t.q90
assert t.shape[0]==40
save(t.sort_values('delta'),'actions')
print(t.groupby('m').delta.agg(['sum','count']))
