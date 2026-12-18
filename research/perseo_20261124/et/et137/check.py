from lock import *
y=read('outcome')
v=np.where(y.valid,y.up.astype(float)-y.dn.astype(float),np.nan)
p=pd.read_csv('et137/pairs.csv')
t=pd.read_csv('et137/monthly.csv')
key=['market','date']
p['delta']=100*(v[p.sel]-v[p.ctrl])
for (m,d),g in p.groupby(key):
    r=t[(t.market==m)&(t.date==d)].iloc[0]
    assert np.isclose(r.dnet,np.mean(g.delta.values),equal_nan=True)
    assert np.isclose(r.near,g.delta[abs(g.rs-g.rc)<=.02].mean(),equal_nan=True)
    for k in ['I','R']:
        assert np.isclose(r[k],100*(v[g.sel[g[k]<=2]].mean()-v[g.sel].mean()) if r.n==10 else np.nan,equal_nan=True)
b=pd.read_csv('et137/support.csv')
b['delta']=100*(v[b.sel]-v[b.ctrl])
q=t.merge(b.groupby(key).delta.agg(['size','count','mean']).reset_index(),on=key,how='left')
q[['size','count']]=q[['size','count']].fillna(0)
assert (q['size']>=q.close).all()
q[key+['n','size','count','mean']].to_csv('et137/support_monthly.csv',index=False)
for m,g in q[q.date>='2024'].groupby('market'):
    a=g[g.n>0]
    print(m,len(g),g['size'].sum(),(g['size']==10).sum(),len(a),a['size'].sum(),a['count'].sum(),a['mean'].count(),a['mean'].mean(),(a['count']==10).sum())
