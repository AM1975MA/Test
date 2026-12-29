import numpy as np
from scipy.sparse.csgraph import connected_components
from .data import C
from .features import roll

def screening(p,x):
    adv=roll(p['close']*p['volume'],21)
    ok=p['ok']&p['member']&p['ordinary']&(adv>=C['adv_min'])&(x['sd21']>0)
    for a in x.values():
        ok &= np.isfinite(a)
    return adv,ok

def winners(window,adv,eligible,ids):
    ix=np.flatnonzero(eligible)
    if not ix.size:
        return ix,ix,ix
    a=window[:,ix]
    z=a-a.mean(axis=0)
    z/=np.linalg.norm(z,axis=0)
    _,labels=connected_components(z.T@z>C['clone_corr'],directed=False)
    order=np.lexsort((ids[ix],-adv[ix],labels))
    keep=ix[order[np.r_[True,np.diff(labels[order])!=0]]]
    return np.sort(keep),ix,labels
