"""EQ19D. Mantenere i piani incompleti identici e intervenire solo sulle coppie dirette."""
from pathlib import Path
import numpy as np,pandas as pd
C=Path('eq19d');D=Path('tmp19d');D.mkdir(exist_ok=True)
cat=pd.Index(np.load('tmp12/prices_TR.npz')['tickers'][:1848])
v=pd.read_csv('tmp19c/scelte.csv.gz')
assert (v.j.to_numpy()==np.repeat(np.arange(91),82)).all()
assert (v.mese.values.reshape(91,82)==pd.period_range('2020-01',periods=82,freq='M').astype(str).to_numpy()).all()
p=np.load('tmp19c/pairs.npz')
a=p['R149']
direct=cat.get_indexer(v[['eq1','eq2']].values.ravel()).reshape(a.shape)
ok=v.n.values.reshape(a.shape[:2])==2
assert ok.sum()==3487 and ok[-1].sum()==43
assert (a<1848).all() and (direct[ok]>=0).all()
np.testing.assert_equal(np.sort(direct[ok]),a[ok])
plans=dict(U109=p['U109'],R149=a)
for k,i in [('PRIMO',0),('META',0),('SECONDO',1)]:
 b=a.copy();b[ok,0]=direct[ok,i];b[ok,1]=1848
 np.testing.assert_equal(b[~ok],a[~ok]);plans[k]=b
np.savez(D/'pairs.npz',**plans)
src=Path('eq19/conto.py').read_text().replace("Path('eq19')","Path('eq19d')").replace("'tmp19","'tmp19d")
src=src.replace('    return code', '''    code=code.replace(";q['dist']=np.load(T/tag/'dist_TR.npy')","")
    needle="w=np.ascontiguousarray((ids<1848)*.5)"
    assert code.count(needle)==1
    return code.replace(needle,needle+"\\n   if label in ('PRIMO','SECONDO'): w[(ids[:,0]<1848)&(ids[:,1]==1848),0]=1.")
''')
exec(src,{'__name__':'__main__'})
