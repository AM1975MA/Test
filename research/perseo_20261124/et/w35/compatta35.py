"""Mantiene stime, errori, scelte e tracce. Le matrici dei coefficienti per le sole metà si rigenerano con stima35.py."""
from insieme35 import *
for a in sorted(q.glob("stime_*.npz")):
    if 'FULL' in a.name:continue
    with np.load(a) as z:
        if 'beta0' not in z:continue
        d={k:z[k] for k in z if not k.startswith('beta')}
    out=a.with_suffix('.tmp.npz')
    np.savez_compressed(out,**d)
    with np.load(out) as check:
        for k,v in d.items():np.testing.assert_equal(check[k],v)
    out.replace(a)
