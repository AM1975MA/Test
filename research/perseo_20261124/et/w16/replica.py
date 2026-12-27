from pathlib import Path
import numpy as np,sys
sys.path.insert(0,'W11')
import prova
prova.scen={'base':{}}
for m in ['TR','USA','EU']:
    prova.B=Path('W16').resolve()
    prova.area(m)
    for field in ['nav','ordini']:
        fn=f'{m}_{field}.npz'
        a=np.load('W11/'+fn);b=np.load('W16/'+fn)
        for k in b.files:np.testing.assert_array_equal(a[k],b[k])
        print(m,field,len(b.files),'OK',flush=True)
