from measure import *
from sklearn.metrics import roc_auc_score
from scipy.stats import spearmanr
a=data()
assert len(a)==37519 and a.valid.sum()==35957
t=pd.read_csv('et144/monthly.csv').set_index(['m','date'])
z=pd.read_csv('et144/monthly_rankR.csv').set_index(['m','date','k'])
lock=pd.read_csv('et144/lock.csv').set_index(['market','date'])
assert (lock.last_end<lock.index.get_level_values(1)).all()
assert np.allclose(a.A,a.AB+a.fall) and a.A.between(0,1).all()
def check(y,x,s):
    if y.nunique()==2:assert abs(roc_auc_score(y,x)-s)<1e-8
    else:assert pd.isna(s)
for key,b in a.groupby(['market','date']):
    assert np.array_equal(np.sort(b.rankR),np.arange(1,len(b)+1))
    v=b[b.valid]
    if len(v):
        assert np.isclose(v.pct.mean(),.5)
        assert np.isclose(spearmanr(v.C,v.gain).statistic,t.loc[key,'C_rho'])
    for k in [1,2,5,10,20,50,len(b)]:
        h=v[v.rankR<=k];e=h[h['tail']]
        r=z.loc[key+('top'+str(k) if k<len(b) else 'all',)]
        assert len(h)==r.n and len(e)==r.ext
        check(h['tail'],h.A,r.A)
        check(e.up,e.B,r.B)
        check(h.up,h.AB,r.AB)
print('OK 102 plans, 714 subsets, 35957 valid')
