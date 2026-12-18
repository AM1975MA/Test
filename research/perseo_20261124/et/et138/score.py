from freeze import *
a=pd.read_csv(D/'locked.csv',float_precision='round_trip')
f=read('forecast');y=read('outcome')
assert f[key+['ticker']].equals(y[key+['ticker']])
a[['end','valid','up','dn']]=y.loc[a.row,['end','valid','up','dn']].to_numpy()
assert not (a.up&a.dn).any()
records=[];hist=[]
for m,p in a.groupby('market'):
    seen=[]
    for d,g in p.groupby('date'):
        if not g.valid.all():continue
        assert len(g)==10 and g.end.nunique()==1 and g.end.iloc[0]>d
        past=[r for r in seen if r[0]<d]
        nu=sum(x[1] for x in past);ne=sum(x[2] for x in past)
        base=(1+nu)/(2+ne)
        seen.append((g.end.iloc[0],sum(g.up),sum(g.up)+sum(g.dn)))
        hist.append([m,d,len(past),max([x[0] for x in past],default=''),nu,ne,base])
        for group,mask in [('all',g.R<0),('open',g.alternatives>0),('fixed',g.alternatives==0),('cell',g.R<0)]:
            v=g[mask&(g.up|g.dn)].sort_values('R',ascending=False)
            t=v.up.to_numpy(bool)
            i,j=np.where(t[:,None]&~t[None,:])
            if group=='cell':
                same=v.cell.values[i]==v.cell.values[j];i,j=i[same],j[same]
            n=min(sum(t),sum(~t))
            for method in scores+['freq','coin']:
                x=v[method].values if method in scores else np.full(len(v),base if method=='freq' else .5)
                auc=dis=brier=tp=tn=np.nan
                if len(i):
                    dif=x[i]-x[j]
                    auc=.5+.5*np.sign(dif).mean()
                    if group!='cell':dis=.5+.5*np.sign(x[t][:n]-x[~t][:n]).mean()
                if len(v) and method not in ['R','I','VOL'] and group!='cell':
                    brier=((x-t)**2).mean()
                    if t.any():tp=(.5+.5*np.sign(x[t]-.5)).mean()
                    if (~t).any():tn=(.5-.5*np.sign(x[~t]-.5)).mean()
                records.append([m,d,group,method,sum(t),sum(~t),len(i),auc,dis,brier,tp,tn])
pd.DataFrame(hist,columns=key+['past','last','u','ext','freq']).to_csv(D/'history.csv',index=False)
v=pd.DataFrame(records,columns=key+'group method up dn pairs auc dis brier tp tn'.split())
assert set(map(tuple,v[key].values))==set(map(tuple,pd.read_csv('et137/c/monthly.csv')[key].values))
v.to_csv(D/'monthly.csv',index=False)
v['year']=v.date.str[:4]
v['month']=v.date.str[:7]
rows=[]
for period,w in [('main',v[v.year>='2024']),('early',v[v.year<'2024']),*v.groupby('year')]:
    for (m,g,k),z in w.groupby(['market','group','method']):
        rows.append([period,m,g,k,len(z),z.auc.count(),z.brier.count(),z.up.sum(),z.dn.sum(),z.pairs.sum(),*z[['auc','dis','brier','tp','tn']].mean()])
s=pd.DataFrame(rows,columns='period market group method months info scored up dn pairs auc dis brier tp tn'.split())
s.to_csv(D/'summary.csv',index=False)
print(s.query("period=='main' and group=='all'").round(4).to_string(index=False))
q=v[(v.group=='all')&(v.year>='2024')].pivot(index='month',columns=['market','method'],values=['auc','brier']).reindex(pd.period_range('2024-01','2026-10',freq='M').astype(str))
cols={}
for m in ['USA','EU','TR']:
    for met,k in [('auc','coin'),('auc','N'),('brier','N'),('brier','coin'),('brier','freq')]:
        cols[m,met,k]=(q[met,m,'P']-q[met,m,k])*(1 if met=='auc' else -1)
x=pd.DataFrame(cols)
rng=np.random.default_rng(138);rows=[]
for block in [3,6,12]:
    ids=(rng.integers(34,size=(12000,-(-34//block),1))+np.arange(block))%34
    ids=ids.reshape(12000,-1)[:,:34]
    b=np.nanmean(x.values[ids],axis=1)
    assert np.isfinite(b).all()
    mu=x.mean().values;se=b.std(0,ddof=1)
    assert (se>0).all()
    c=np.quantile(np.max(abs((b-mu)/se),axis=1),.95)
    for k,n,avg,r in zip(x.columns,x.count(),mu,se*c):
        rows.append([*k,block,n,avg,avg-r,avg+r])
bands=pd.DataFrame(rows,columns='market metric control block months diff low high'.split())
bands.to_csv(D/'bands.csv',index=False)
print(bands.groupby(['market','metric','control']).agg({'diff':'mean','low':'min','high':'max'}).round(4))
