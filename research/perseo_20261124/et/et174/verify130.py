"""Riscontro di tutte le impronte ET130, inclusi i ranghi, le scale e le proposte."""
from pathlib import Path
import sys,types,os,shutil
import pandas as pd,numpy as np
from freeze import D,K,rd,save
sys.path.insert(0,'et130')
q=Path('private/ETF/Perseo_Q_Ricerca_20261213.zip')
alias=Path('inputs/ETF')/q.name
if not alias.exists():
    alias.parent.mkdir(exist_ok=True,parents=True)
    try:os.link(q,alias)
    except OSError:shutil.copyfile(q,alias)
import modelli as old
old.args=types.SimpleNamespace(lock=False)
# old.lock() also asserts byte parity of each archived prediction digest, selection and adjustment.
tape=old.lock()
new=rd(D/'forecasts.csv.gz')
plans=rd(D/'balance_plan.csv').set_index(['m','date'])
orig=rd('et130/lock/previsioni.csv').set_index(['market','date'])
rows=[]
for m,dt,t,g,z,v,p,take in tape:
    errors=[];n=0
    if dt>='2024-01':
        u=new[(new.market==m)&(new.date==dt)]
        assert list(g.ticker)==list(u.ticker)
        n=len(u)
        for k,r in [('A0',z['L03']['0']),('A1',z['L03'][take['L03']]),
                    ('S0',-z['L051']['scale']),('S1',-z['L051'][take['L051']])]:
            errors.append(np.max(np.abs(u[k].to_numpy()-r)))
        f=plans.loc[m,dt]
        pos,neg,cen=(z[k][take[k]] for k in ('L050','L051','L052'))
        for j in range(3):
            A=u['A'+str(j)].to_numpy();O=u.sign.to_numpy()
            E=A*(O*pos+(1-O)*neg)+(1-A)*cen
            a,b=pd.Index(u.ticker).get_indexer([f.fav,f.mate]);assert min(a,b)>=0
            errors.append(abs(f['spread'+str(j)]-(E[a]-E[b])))
    assert max(errors,default=0)<1.e-12
    rows.append(dict(m=m,date=dt,n=len(g),original_hash=orig.loc[m,dt].sha256,checked=n,error=max(errors,default=0)))
assert len(rows)==174 and sum(x['checked'] for x in rows)==55088
save(pd.DataFrame(rows),'check130.csv')
print('ET130 · 174 impronte, selezioni e residui identici. Nuove righe riconciliate',len(new))
