"""Audit exact integer products vs original log ties, without outcomes."""
from base import *
r=rd(D/'b/orders.csv.gz')
v=rd(L/'orders.csv.gz')
assert r.row.equals(v.row)
clock=rd(D/'b/clock.csv')
a=[];start=0;old=[]
for rec in clock.itertuples():
    end=start+rec.n;g=v.iloc[start:end];h=r.iloc[start:end]
    start=end
    assert np.array_equal(np.sort(g.ET90),np.arange(1,len(g)+1))
    u=g.ET90.to_numpy();w=g.ORIG.to_numpy()
    idx=np.where(u<=20)[0]
    prior=-np.log(w[idx])-np.log(u[idx])
    p=u[idx]*w[idx]
    past=u.copy();past[idx[np.lexsort((w[idx],u[idx],-prior))]]=np.arange(1,21)
    correct=u.copy();correct[idx[np.lexsort((u[idx],p))]]=np.arange(1,21)
    assert np.array_equal(h.R,correct)
    old.append(past)
    a.append(dict(market=rec.market,date=rec.date,tie=len(np.unique(p))<20,changed=(past!=correct).sum(),
          within10=((past!=correct)&(past<=10)).sum(),**{'cross'+str(k):((past<=k)!=(correct<=k)).sum() for k in [2,5,10]}))
r['R']=np.concatenate(old)
prior_hash=hashlib.sha256(gzip.compress(r.to_csv(index=False).encode(),mtime=0)).hexdigest()
assert prior_hash=='208a7c1b5fdca5abaada8b094e4eb0a830a9b4e9ff5ddc97aff20a59abceccab'
save(a,D/'b/ties.csv')
print(pd.DataFrame(a).groupby('market').sum(numeric_only=True))
