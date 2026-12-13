"""Growth stability at three nested horizons. Input stops before the order."""
import numpy as np
from crescita import growth

HORIZONS=(20,40,60)
def measure(history):
    px=np.asarray(history,float)
    if px.ndim!=1: raise ValueError('single history expected')
    idx=np.flatnonzero(np.isfinite(px)&(px>0))[-101:]
    if len(idx)<101: return None
    p=px[idx]
    r={'gaps101':int((idx<len(px)-101).sum()),'span':len(px)-idx[0]}
    for h in range(20,101,20):
        r[f'R{h}']=p[-1]/p[-1-h]-1
    for h in HORIZONS:
        g,g1,g2=[growth(np.diff(np.log(p[100-h-i:101-i:5]))) for i in (0,20,40)]
        r.update({f'G{h}':g,f'prev{h}':g1,f'past{h}':g2,f'D{h}':g-g1,f'A{h}':g-2*g1+g2})
    return r
