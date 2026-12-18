from score147 import *
from scipy.stats import kendalltau,spearmanr
def nonties(x):
    n=np.unique(x,return_counts=True)[1]
    return (len(x)**2-n@n)//2
a=joined()
assert len(a)==37519 and a.valid.sum()==35957
lock=pd.read_csv('et147s/lock.csv').set_index(['m','date'])
base=pd.read_csv('et144/lock.csv').set_index(['market','date'])
p=pd.read_csv('et147s/pred.csv.gz',float_precision='round_trip')
for key,v in p.groupby(['market','date']):
    u=lock.loc[key]
    assert u.last_end<key[1] and u.train==base.loc[key,'train']==u.up+u.mid+u.dn
    assert hashlib.sha256(v.to_csv(index=False).encode()).hexdigest()==u.sha256
    for c in ['dn','mid','up','ret','pct']:assert np.allclose(v[['%s_%s'%(m,c) for m in models]].mean(axis=1),v['avg_'+c])
count=0
for m,g in a.groupby('market'):
    r=pd.read_csv('et147s/rank_'+m+'.csv').set_index(['date','k','model']).sort_index()
    b=pd.read_csv('et147s/prob_'+m+'.csv').set_index(['date','k','model']).sort_index()
    old=pd.read_csv('et146/monthly.csv').query('m==@m').set_index(['date','k'])
    for d,v in g.groupby('date'):
        for k in [0,20,10,5,2]:
            h=v[v.valid&((k==0)|(v.rankR<=k))]
            t=r.loc[(d,k,'D145')]
            assert len(h)==t.n and old.loc[(d,k),'pairs']==t.ext
            if t.ext:assert np.isclose(t.opp,old.loc[(d,k),'D'])
            if len(h):
                err=sum(((h['avg_'+c]-y.astype(float))**2).mean() for c,y in [('up',h.up),('dn',h.dn),('mid',~h['tail'])])
                assert np.isclose(err,b.loc[(d,k,'avg'),'brier'])
            if t.pairs:
                y=h.gain.values
                ny=nonties(y);assert ny==t.pairs
                for c in ['avg_pct','ltr','D145','angle146']:
                    x=h[c].values;nx=nonties(x)
                    cc=.5+.5*kendalltau(x,y).statistic*np.sqrt(nx/ny) if nx else .5
                    assert np.isclose(cc,r.loc[(d,k,c),'cc'])
                    if nx:assert np.isclose(spearmanr(x,y).statistic,r.loc[(d,k,c),'rho'])
            count+=1
print('OK',len(lock),'dates',count,'subsets')
