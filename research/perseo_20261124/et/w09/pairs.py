from pathlib import Path
import numpy as np,pandas as pd,sys
F=Path('orig/Perseo_F29/frozen').resolve()
sys.path[:0]=[str(F),str(F/'m6')]
import regenerate_f7 as r
import m6
m6.ROOT=F
dst=Path('rebuild')/sys.argv[1]
cut=None if sys.argv[1]=='full' else m6.CUT
a,b,n=[pd.read_pickle(dst/(key+'.pkl')) for key in ['return','top','m5']]
cols=[c for c in a if c[:2] in ('D_','M_','W_') and '_H' in c]
assert n[m6.K].equals(a[m6.K]) and n[m6.K].equals(b[m6.K])
n['active']=a[cols].notna().all(axis=1)&b[cols].notna().all(axis=1)
n['ridge_raw']=a.D_H21_M6_R12;n['top_raw']=b.D_H21_M6_R12
m6.parents=lambda cut:n
def prices(m,cut):
 z=np.load(F/'corrette'/f'{m}.npz'); dates=pd.DatetimeIndex(z['dates']); use=dates<=cut
 return pd.DataFrame(z['open'][use],index=dates[use],columns=z['names'])
m6.prices=prices
q,*_=m6.build(cut)
assert (q.known<q.date).all()
s=Path(F/'m6/m6.py').read_text()
s=s[s.index('def fit('):s.index('def choose(')].replace("np.array([counts.loc[(mo,m)]*mk.loc[mo] for mo,m in zip(train.month,train.market)])","counts.reindex(pd.MultiIndex.from_frame(train[['month','market']])).values*mk.reindex(train.month).values")
s=s.replace('w=w.to_numpy()/counts','w=w.to_numpy()/(counts').replace('train.month).values;w=w/w.sum()','train.month).values);w=w/w.sum()')
exec(s,m6.__dict__)
p,co=m6.fit(q)
co.to_csv(dst/'coef.csv',index=False)
assert (pd.to_datetime(co.max_maturity)<pd.to_datetime(co.month)).all()
old=r.syn.source(cut)
print('M6',len(co),len(p),p.pr.count(),flush=True)
for field in ['pr','pd','y','dd']:
 print(field,(old[field]-p[field]).abs().max(),flush=True)
 np.testing.assert_allclose(p[field],old[field],atol=1.e-10,rtol=0)
pd.testing.assert_frame_equal(p[['market','date','a','b']],old[['market','date','a','b']])
p.to_pickle(dst/'pairs.pkl')
