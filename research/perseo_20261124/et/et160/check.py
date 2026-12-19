from pathlib import Path
import numpy as np,pandas as pd
D=Path('et160')
def read(p):return pd.read_csv(p,float_precision='round_trip')
t=read(D/'pred.csv.gz')
assert len(t)==37519 and not t.duplicated(['market','ticker','date']).any()
old=read('et159/pred.csv.gz')
cols=['market','date','ticker','end','vol','A','F','L','late','HA','HF','HL']
pd.testing.assert_frame_equal(t[cols],old[cols],check_exact=True)
assert (D/'train.csv').read_bytes()==Path('et159/train.csv').read_bytes()
tr=read(D/'train.csv')
assert len(tr)==102 and (tr['last']<tr.date).all()
assert all(x.ntrain.is_monotonic_increasing for _,x in tr.groupby('m'))
w=t.dropna(subset=['A'])
assert np.allclose((w.up+w.down)/2,w.L) and w.sessions.min()>=15
a=read(D/'top.csv')
o=read('et159/top.csv')
for k in 'AFL':
 for v in ['A','F','time','late','observed']:
    assert np.allclose(a[a.model==k]['valid' if v=='observed' else v],o[o.model=='H'+k][v])
q=read(D/'quality.csv')
assert (q.TP+q.FP+q.TN+q.FN==q.n).all()
assert read(D/'comparison.csv').primary.sum()==3
print('OK')
