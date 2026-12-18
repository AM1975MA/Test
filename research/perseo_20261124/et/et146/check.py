from score146 import *
a=data()
assert len(a)==37519 and a.valid.sum()==35957
r=pd.read_csv('et146/monthly.csv').set_index(['m','date','k'])
p=pd.read_csv('et146/pred.csv.gz',float_precision='round_trip')
l=pd.read_csv('et146/lock.csv').set_index(['m','date'])
s=pd.read_csv('et146/states_monthly.csv').query("zone==0 and state=='O4'").set_index(['m','date','k'])
for key,v in p.groupby(['market','date']):
    assert l.loc[key,'last_end']<key[1] and hashlib.sha256(v.to_csv(index=False).encode()).hexdigest()==l.loc[key,'sha256']
    h=a.loc[v.row];h=h[h.valid]
    for k in (0,20,50,10,5,2):
        b=h[h.rankR<=k] if k else h
        x=b[b.up];y=b[b.dn]
        good=abs(x.q.values[:,None]-y.q.values)<=.05
        t=r.loc[key+(k,)]
        assert good.sum()==t.pairs
        for c in ('D','omega','State4','Trans','omit_o4'):
            diff=x[c].values[:,None]-y[c].values
            if good.any():assert abs(t[c]-((diff[good]>0).mean()+.5*(diff[good]==0).mean()))<1e-8
        if k in (0,20):
            ix=x.oct.values[:,None];iy=y.oct.values
            ok=good&(ix>0)&(iy>0)&((ix==4)^(iy==4))
            assert s.loc[key+(k,),'pairs']==ok.sum()
            if ok.any():assert abs(((ix==4)&ok).sum()/ok.sum()-t.O4)<1e-8
assert len(pd.read_csv('et146/refit.csv'))==71
print('OK 102 locks, 612 subsets, 204 O4 checks, 71 families')
