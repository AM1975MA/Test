"""Riscontro dei conti comuni al primo piano e all'estensione, più collegamento a F06D."""
from pathlib import Path
import numpy as np,pandas as pd,sys
assert __debug__
P,Q,D=map(Path,sys.argv[1:4])
for m in ['TR','USA','EU']:
    for tipo,z in [('nav','saldi'),('ordini','ordini')]:
        with np.load(P/f'{m}_{tipo}.npz') as a,np.load(Q/f'{m}_{tipo}.npz') as b,np.load(D/f'{m}_{z}.npz') as c:
            assert len(a.files)==1024+('days' in a.files)
            for k in a.files:np.testing.assert_array_equal(a[k],b[k])
            for s in ['c1','c2','s1','s2']:
                np.testing.assert_array_equal(b['lungo_FULL_'+s+'_I'],c['I_'+s])
    print(m,'1024 conti invariati, 4 conti I uguali a F06D')
