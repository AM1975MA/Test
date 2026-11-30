"""Loss di ranking per data, gate di mercato e confronto delle classifiche."""
import numpy as np
from scipy.optimize import minimize
from scipy.stats import rankdata


def percentile(v):
    return (rankdata(v)-.5)/len(v)


def design(x):
    centered=x[:,:11]-.5
    return np.column_stack([centered,np.abs(centered),centered*(x[:,-2,None]-.5),
                            centered*(x[:,-1,None]-1.)])


def experts(pos):
    n=len(pos)
    return np.column_stack([.5-(pos-.5)/n,(pos<=5).astype(float),(pos<=20).astype(float)])


def sample(x,y):
    good=np.isfinite(y)
    if good.sum()<4:
        return None
    x=x[good];p=y[good]
    q=p/p.sum()
    winners=p>=.75
    if winners.any():
        q=.5*q+.5*winners/winners.sum()
    return x,q


def fit(rows,weights=None):
    """The log normaliser is individual to each date/shortlist."""
    usable=[i for i,row in enumerate(rows) if row is not None]
    if not usable:
        raise ValueError('Nessuna data osservabile')
    data=[rows[i] for i in usable]
    w=np.ones(len(data)) if weights is None else np.asarray(weights)[usable]
    w=w/w.sum()
    sizes=np.array([len(x) for x,_ in data])
    start=np.r_[0,np.cumsum(sizes)[:-1]]
    mass=np.repeat(w,sizes)
    x=np.ascontiguousarray(np.vstack([x for x,y in data]),dtype=float)
    target=mass*np.concatenate([y for x,y in data])
    grad0=target@x
    def objective(beta):
        z=x@beta
        shift=np.maximum.reduceat(z,start)
        scaled=np.exp(z-np.repeat(shift,sizes))
        totals=np.add.reduceat(scaled,start)
        prob=scaled/np.repeat(totals,sizes)
        loss=w@(np.log(totals)+shift)-grad0@beta+.02*(beta@beta)
        gradient=(mass*prob)@x-grad0+.04*beta
        return float(loss),gradient
    opt=minimize(objective,np.zeros(x.shape[1]),method='L-BFGS-B',jac=True,
                 options={'maxiter':80,'ftol':1.e-11,'gtol':1.e-7})
    if not opt.success:
        raise RuntimeError(opt.message)
    return opt.x


def risk_leads(vol,future):
    good=np.isfinite(vol)&np.isfinite(future)
    a=rankdata(vol[good]);b=rankdata(future[good])
    return int((a-a.mean())@(b-b.mean())>0)


def distances(states,current):
    scale=np.maximum(states.std(axis=0),.01)
    return np.mean(((states-current)/scale)**2,axis=1)


def combine(a,b):
    return .5*(percentile(a)+percentile(b))-.5
