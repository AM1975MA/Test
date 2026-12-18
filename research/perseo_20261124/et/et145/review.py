from score import *
from scipy.optimize import linear_sum_assignment
import zipfile,io,os
from assi import assi
a=data();assert len(a)==37519 and a.valid.sum()==35957
lock=pd.read_csv('et145/lock.csv').set_index(['m','date'])
assert (lock.last_end<lock.index.get_level_values(1)).all()
r=pd.read_csv('et145/monthly.csv').set_index(['m','date','k','lim'])
s=pd.read_csv('et145/states.csv').set_index(['m','date','zone','state'])
out=[]
for (m,d),v in a.groupby(['market','date']):
    p=v[pd.read_csv('et145/pred.csv.gz',nrows=0).columns]
    assert hashlib.sha256(p.to_csv(index=False).encode()).hexdigest()==lock.loc[(m,d),'sha256']
    h=v[v.valid]
    for k in (0,50,20,10,5,2):
        b=h[h.rankR<=k] if k else h
        x=b[b.up];y=b[b.dn]
        dist=abs(x.q.values[:,None]-y.q.values)
        good=dist<=.05
        t=r.loc[(m,d,k,.05)]
        assert good.sum()==t.pairs
        for c in ('P','sign','D','Full','Oct'):
            diff=x[c].values[:,None]-y[c].values
            if good.any():assert abs(t[c]-((diff[good]>0).mean()+.5*(diff[good]==0).mean()))<1e-8
        if not k:
            for n in range(1,10):
                tt=s.loc[(m,d,0,n)]
                def flag(u):
                    ok=u.oct>0
                    if n==9:return np.where(ok&(u.prev>0),((u.prev==7)&(u.oct==8)).astype(int),np.nan)
                    return np.where(ok,(u.oct==n).astype(int),np.nan)
                delta=flag(x)[:,None]-flag(y)
                assert ((delta==1)&good).sum()==tt.win and ((abs(delta)==1)&good).sum()==tt.pairs
        i,j=linear_sum_assignment(np.where(good,dist,1e5))
        ok=good[i,j]
        w=dict(m=m,date=d,k=k,pairs=ok.sum())
        for c in ('P','sign','D','Full','Oct'):
            diff=x[c].values[i[ok]]-y[c].values[j[ok]]
            w[c]=.5+.5*np.sign(diff).mean() if len(diff) else np.nan
        out.append(w)
save(pd.DataFrame(out),'disjoint')
assert not (a.up&a.dn).any()
print('OK 102 locks, 612 subsets, 918 states')
