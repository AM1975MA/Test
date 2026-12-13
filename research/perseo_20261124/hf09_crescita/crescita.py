"""HF09 • an increasing path broken into equally long, disjoint intervals."""
import numpy as np

def growth(returns):
    """Positive interval share times squared positive mean / mean square."""
    x=np.asarray(returns,dtype=float)
    if x.ndim!=1 or not x.size or not np.isfinite(x).all():
        raise ValueError('Expected finite block log returns')
    tot=x.sum()
    if tot<=0:return 0.
    return min(1.,float((x>0).mean()*tot**2/(x.size*(x@x))))

def measure(price):
    p=np.asarray(price,float)
    if p.ndim!=1:raise ValueError('Expected a single history')
    ids=np.flatnonzero(np.isfinite(p)&(p>0))[-64:]
    if ids.size!=64:return None
    v=p[ids]
    a=np.diff(np.log(v[::7]))
    w=np.diff(np.log(v[-61::5]))
    g21,g63=growth(a[-3:]),growth(a)
    return dict(G21=g21,G63=g63,G=(g21+g63)/2,G60=growth(w),
                R21=v[-1]/v[-22]-1,R63=v[-1]/v[0]-1,
                n21=int((a[-3:]>0).sum()),n63=int((a>0).sum()),missing=64-int((ids>=len(p)-64).sum()))

def confirmed(near,lower_vol,better_path,better_growth):
    return near & lower_vol & better_path & better_growth
