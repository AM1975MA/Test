import os,sys,inspect
sys.path.insert(0,'et154')
from panel154 import *
a=build()
src=inspect.getsource(build)
assert src.count('        for dt,g')==1
src=src.replace('        for dt,g','        mult=np.resize([.01,10.,100.],len(tick));op*=mult;c*=mult\n        for dt,g')
ns=dict(build.__globals__);exec(src,ns)
b=ns['build']()
for k in ['ret','r5','r21','r63','draw','vol63']:
    print(k,np.nanmax(abs(a[k]-b[k])),flush=True)
    assert np.allclose(a[k],b[k],rtol=0,atol=1e-10,equal_nan=True)
for m,g in a[a.date>='2024'].groupby('m'):
    print(m,len(g),g.ret.isna().sum(),g.vol63.lt(.005).sum(),g.missing.sum(),g.vol63.quantile([.1,.5,.9]).values,flush=True)
