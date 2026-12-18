"""L07. Reconstruct the frozen order without loading new outcomes."""
import numpy as np,pandas as pd,sys,gzip,hashlib,itertools
from pathlib import Path
from scipy.stats import rankdata
sys.path.insert(0,'et131')
from freeze import panel,history,rd,ID,M,key,save,digest,annual_key
D=Path('et132');L=D/'lock';O=D/'out'
base=['ORIG','VOL','ET90','L07']
def data132():
    a=panel()
    c=rd('et130/lock/scelte.csv').query("layer=='L07'")
    assert len(c)==174 and (c['last'].fillna('')<c.cut).all() and (c.cut==c.date.map(annual_key)).all()
    g=a[a.ok&a.rep].merge(c[key+['selected','last','train']].rename(columns={'selected':'rule'}),on=key,validate='m:1',how='left')
    assert not g.rule.isna().any() and not g.duplicated(key+['position']).any()
    assert not g.duplicated(key+['family_id']).any()
    return g
def scores(g):
    r={k:rankdata(x) for k,x in [('ET90',g.p),('vol',g.lv),('AN',g.A*g.N),('ORIG',-g.position)]}
    for l,h in itertools.combinations(list(r),2):r[l+'+'+h]=(r[l]+r[h])/2
    return dict(ORIG=r['ORIG'],VOL=r['vol'],ET90=r['ET90'],L07=r[g.rule.iat[0]])
def order(score,g):
    assert np.isfinite(score).all()
    ranks=np.empty(len(g),dtype=np.int32)
    ranks[np.lexsort((g.position,-score))]=np.arange(1,len(g)+1)
    return ranks
def lock():
    a=data132();orders=[];log=[]
    for (m,t),g in a.groupby(key):
        z=scores(g);v=pd.DataFrame(dict(row=g.row.to_numpy(),**{k:order(x,g) for k,x in z.items()}))
        orders.append(v)
        log.append(dict(market=m,date=t,n=len(g),rule=g.rule.iat[0],cut=g.cut.iat[0],last=g['last'].iat[0],
                   train=g.train.iat[0],hash_order=digest(v.to_numpy(dtype='<i4')),hash_scores=digest(np.array(list(z.values()),dtype='<f8'))))
    v=pd.concat(orders).sort_values('row')
    assert len(log)==174 and v.row.is_unique
    save(log,L/'clock.csv')
    (L/'orders.csv.gz').write_bytes(gzip.compress(v.to_csv(index=False).encode(),mtime=0))
    print(len(v),len(log))
def joined():
    a=data132();b=rd(L/'orders.csv.gz')
    assert np.array_equal(a.row,b.row)
    a=a.merge(b,on='row',validate='1:1')
    y=history()
    assert a[ID].reset_index(drop=True).equals(y.iloc[a.row][ID].reset_index(drop=True))
    a=a.merge(y,on=ID,validate='1:1')
    assert len(a)==len(b) and not ((a.up|a.dn)&~a.valid).any()
    return a
def auc(y,x):
    n=y.sum()
    return (rankdata(x)[y].sum()-n*(n+1)/2)/(n*(len(y)-n)) if 0<n<len(y) else np.nan
def parity():
    a=joined();r=rd('et130/out/modelli.csv').query("layer=='L07'").set_index(['market','month'])
    ref=rd('et119/out/predictive_months.csv').query("universe=='rep'").set_index(['market','month'])
    log=[]
    for (m,t),g in a.groupby(key):
        z=scores(g)
        for k,x in z.items():assert np.array_equal(order(x,g),g[k])
        if not g.complete.all() or t<'2024':continue
        ok=g.valid.to_numpy();y=g.up.to_numpy()[ok]
        if not 0<y.sum()<len(y):continue
        b=r.loc[m,t[:7]];d=ref.loc[m,t[:7]]
        assert b.n==ok.sum()==d.n
        values=[auc(y,z[k][ok]) for k in ['L07','ET90','VOL','ORIG']]
        err=max(abs(np.array(values)-[b.new,b.ref,b.simple,d.auc_orig]))
        assert err<1e-11
        log.append(dict(market=m,month=t[:7],n=ok.sum(),max_error=err))
    assert len(r)==len(log)==95
    save(log,L/'parity.csv')
    print(len(log),max(x['max_error'] for x in log))
if __name__=='__main__':lock();parity()
