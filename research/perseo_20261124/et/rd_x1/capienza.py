"""X2. Somma di cinque limiti conclusi, senza alcuna capienza del giorno corrente."""
import numpy as np
def retro(e,lim):
    v=np.minimum(e['med'],e['vol'])
    n=np.where(e['ok'] & np.isfinite(v)&(v>0),np.floor(lim*v),0.)
    cs=np.vstack((np.zeros((1,v.shape[1])),n.cumsum(0)))
    z=np.zeros_like(n)
    z[5:]=cs[5:-1]-cs[:-6]
    return z
def verifica(e,o,lim):
    # Seconda realizzazione, senza cumulata temporale, su tutti gli acquisti realizzati.
    js,idx=np.unique(o['id'],return_inverse=True)
    pos=np.zeros(len(js))
    ix=np.flatnonzero(o['qty']>0)
    k=o['day'][ix].astype(int)
    assert (k>=5).all()
    rolled=k[:,None]-np.arange(1,6)
    col=o['id'][ix,None]
    v=np.minimum(e['med'][rolled,col],e['vol'][rolled,col])
    bound=np.where(e['ok'][rolled,col]&np.isfinite(v)&(v>0),np.floor(lim*v),0).sum(1)
    inv=np.zeros((len(o),len(js)))
    inv[np.arange(len(o)),idx]=o['qty']
    assert (inv.cumsum(0)[ix,idx[ix]]<=bound).all()
    return len(ix)
