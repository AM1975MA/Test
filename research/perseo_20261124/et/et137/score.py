from lock import read,pd,np
f,y=read('forecast'),read('outcome')
k=['market','date','ticker']
assert f[k].equals(y[k]) and not (y.up&y.dn).any()
p=pd.read_csv('et137/pairs.csv',float_precision='round_trip')
for key in ['sel','ctrl']:
    assert f.loc[p[key],k[:2]].reset_index(drop=True).equals(p[k[:2]])
    assert not p[key].duplicated().any()
assert set(p.sel).isdisjoint(p.ctrl)
y['net']=y.up.astype(int)-y.dn.astype(int)
z=y[f.ok&f.rep&y.valid&~y.index.isin(p.sel)].groupby(k[:2]).net.mean()
out=[]
for (m,d),g in p.groupby(k[:2]):
    a=y.loc[g.sel].reset_index(drop=True)
    b=y.loc[g.ctrl].reset_index(drop=True)
    gap=(g.rs-g.rc).to_numpy()
    valid=(a.valid&b.valid).to_numpy()
    near=valid&(abs(gap)<=.02)
    r=dict(market=m,date=d,n=valid.sum(),close=near.sum(),gap=100*gap.mean(),distance=100*abs(gap).mean())
    if near.any():
        r['near']=100*(a.net-b.net)[near].mean()
        r['bias']=100*gap[near].mean()
    if valid.all():
        for col in ['up','dn','net']:
            r[col]=100*a[col].mean()
            r['c'+col]=100*b[col].mean()
            r['d'+col]=r[col]-r['c'+col]
        r['all_excl']=r['net']-100*z[m,d]
        for col in ['R','I']:
            r[col]=100*a.net[(g[col]<=2).values].mean()-r['net']
    out.append(r)
t=pd.DataFrame(out)
t['month']=t.date.str[:7]
t.to_csv('et137/monthly.csv',index=False)
rows=[]
for (m,main),q in t.groupby(['market',t.month>='2024']):
    rows.append(dict(market=m,period='2024+' if main else '2022-23',months=q.dnet.count(),near_months=q.near.count(),valid=q.n.sum(),matched=q.close.sum(),pct=100*q.close.sum()/q.n.sum(),**q.drop(columns=['n','close']).mean(numeric_only=True)))
s=pd.DataFrame(rows)
s.to_csv('et137/summary.csv',index=False)
print(s.round(2).to_string(index=False))
u=t[t.month>='2024'].pivot(index='month',columns='market',values=['dnet','near'])
assert u.shape==(34,6)
rng=np.random.default_rng(137)
rows=[]
for l in [3,6,12]:
    ids=(rng.integers(34,size=(12000,-(-34//l),1))+np.arange(l))%34
    v=np.nanmean(u.values[ids.reshape(12000,-1)[:,:34]],axis=1)
    mu=u.mean().values
    se=v.std(axis=0,ddof=1)
    assert np.isfinite(v).all() and (se>0).all()
    c=np.quantile(np.max(abs((v-mu)/se),axis=1),.95)
    for (name,m),avg,err in zip(u.columns,mu,c*se):
        rows.append([l,name,m,avg,avg-err,avg+err])
b=pd.DataFrame(rows,columns='block metric market mean low high'.split())
b.to_csv('et137/bands.csv',index=False)
print(b.groupby(['metric','market']).agg({'low':'min','high':'max'}).round(2))
