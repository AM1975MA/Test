"""Due regressioni per la probabilità di gruppo e confronto tra i suoi due ETF."""
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
from scipy.stats import rankdata


def logistic(records,paired=False,month_weights=None):
    """Ogni mese riceve il peso assegnato, uniforme per default. Scala e intercetta usano solo il train."""
    valid=[i for i,(_,y,w) in enumerate(records) if len(y) and w.sum()>0]
    usable=[(records[i][0],records[i][1],records[i][2]/records[i][2].sum()) for i in valid]
    if not usable:
        return None
    x=np.vstack([a for a,_,_ in usable]);y=np.concatenate([b for _,b,_ in usable])
    mass=np.concatenate([c for _,_,c in usable])/len(usable)
    if month_weights is not None:
        w=month_weights[valid];w=w/w.sum()
        mass=np.concatenate([rate*row[2] for rate,row in zip(w,usable,strict=True)])
    mu=np.zeros(x.shape[1]) if paired else mass@x
    x=x-mu;sd=np.maximum(np.sqrt(mass@(x*x)),.03);x=x/sd
    prior=np.clip(mass@y,1.e-5,1-1.e-5)
    if not paired:
        x=np.column_stack([np.ones(len(x)),x])
    reg=np.full(x.shape[1],.01);start=np.zeros(x.shape[1])
    if not paired:
        reg[0]=0.;start[0]=np.log(prior/(1-prior))
        if np.unique(y).size==1:
            return start,mu,sd,paired
    def loss(w):
        s=x@w
        return mass@(np.logaddexp(0,s)-y*s)+.5*reg@(w*w), (mass*(expit(s)-y))@x+reg*w
    opt=minimize(loss,start,jac=True,method='L-BFGS-B',options={'ftol':1.e-11,'gtol':1.e-7,'maxiter':120})
    if not opt.success:
        raise ValueError(opt.message)
    return opt.x,mu,sd,paired


def predict(params,x):
    w,mu,sd,paired=params
    z=(x-mu)/sd
    return expit(z@w if paired else w[0]+z@w[1:])


def mix_group(p,q,leader_rank):
    return .75*(.65*rankdata(p)+.35*rankdata(q))+.25*rankdata(-leader_rank)
