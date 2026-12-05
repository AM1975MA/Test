"""Chronological ten-open portfolio forecasts and self-financing order ledger."""
import numpy as np
from fasi import H

EXPOSURE = np.array([.25,.50,.75,1.0])
D = 10

def portfolio_inputs(weights,z,vol,cor):
    # weights sum to one per row. Only the small union of candidates is supplied.
    risk=np.sqrt(np.maximum(0,(weights @ (vol[:,None]*cor*vol[None,:]) * weights).sum(1)))
    return np.column_stack([np.ones(len(weights)),weights@z[:,0]/.04,
                            weights@z[:,1:],risk/.05,(weights**2).sum(1),weights@vol/.05]).clip(-8,8)

def correlation(returns, ids):
    a=returns[:,ids]
    a=np.nan_to_num(a-np.nanmean(a,axis=0))
    a/=np.maximum(1e-12,np.linalg.norm(a,axis=0))
    return .5*(a.T@a)+.5*np.eye(len(ids))

def candidates(z,vol,returns,eligible,groups):
    ranked=eligible[np.argsort(-z[eligible,0],kind="stable")]
    if not len(ranked):
        return np.empty(0,int),np.empty((0,0)),np.empty((0,D))
    _,first=np.unique(groups[ranked],return_index=True)
    ids=ranked[np.sort(first)]
    cor=correlation(returns,ids)
    chosen=[0]; allowed=np.ones(len(ids),bool); allowed[0]=False
    corr_sum=cor[0].copy()
    while len(chosen)<min(20,len(ids)):
        # Greedy diversification: penalise positive estimated covariance with current basket.
        score=z[ids,0] - vol[ids]*np.maximum(0,corr_sum/len(chosen))
        j=np.argmax(np.where(allowed,score,-np.inf))
        chosen.append(j); allowed[j]=False; corr_sum+=cor[j]
    ix=np.asarray(chosen)
    subset=ids[ix]
    inv=1/np.maximum(.002,vol[subset])
    w=np.tril(np.broadcast_to(inv,(len(ix),len(ix))))
    w/=w.sum(1,keepdims=True)
    xx=portfolio_inputs(w,z[subset],vol[subset],cor[np.ix_(ix,ix)])
    return subset,w,xx

class Growth:
    def __init__(self):
        self.gram=np.zeros((D,D));self.rhs=np.zeros((D,4))
        self.n=0;self.beta=np.zeros((D,4))
    def add(self,x,out):
        ok=np.isfinite(out)
        if ok.any():
            a=x[ok]; y=np.log1p(out[ok,None].clip(-.25,.25)*EXPOSURE)
            self.gram+=a.T@a/len(a);self.rhs+=a.T@y/len(a);self.n+=1
    def fit(self):
        pen=np.eye(D);pen[0,0]=1e-6
        self.beta=np.linalg.solve(self.gram+pen,self.rhs)

def expected_hold(w,z,vol,returns,model):
    ids=np.flatnonzero(w>1e-8)
    if not len(ids): return 0.
    frac=w[ids].sum()
    xx=portfolio_inputs(w[None,ids]/frac,z[ids],vol[ids],correlation(returns,ids))
    heads=(xx@model.beta)[0]
    return np.interp(frac,np.r_[0,EXPOSURE],np.r_[0,heads])

def target(held, subset, w, xx, z, vol, returns, model):
    # Rank candidate transfers and current holdings at the last known close.
    # A missing personal forecast for a held line uses the cash prior for its return.
    if model.n<24:
        return None
    hold=expected_hold(held,z,vol,returns,model) if np.any(held) else 0.
    empty=-.0015*held.sum()-.0001*(held>1e-8).sum()
    value=hold; best=None
    if empty>value:
        value=empty;best=np.zeros_like(held)
    if len(xx):
        delta=w[:,:,None]*EXPOSURE - held[None,subset,None]
        outside=held.copy();outside[subset]=0
        pred=xx@model.beta
        scores=pred-.0015*(np.abs(delta).sum(1)+outside.sum())-.0001*((np.abs(delta)>1e-8).sum(1)+(outside>1e-8).sum())
        k,q=np.unravel_index(np.argmax(scores),scores.shape)
        if scores[k,q]>value:
            best=np.zeros_like(held);best[subset]=w[k]*EXPOSURE[q]
    return best

class Ledger:
    def __init__(self,n,fee,lag):
        self.cash=10000.;self.qty=np.zeros(n);self.fee=fee;self.lag=lag
        self.pending=None; self.deferred=np.full(n,np.nan);self.orders=[];self.nav=[];self.last=np.full(n,np.nan)
    def weights(self):
        amt=self.qty*np.nan_to_num(self.last)
        return amt/(self.cash+amt.sum())
    def close(self,c):
        ok=np.isfinite(c);self.last[ok]=c[ok]
    def open(self,t,price,signal,terminal=False):
        todo=self.pending if self.lag else signal
        self.pending=signal
        ok=np.isfinite(price) & (price>0)
        self.last[ok]=price[ok]
        value=self.qty*np.nan_to_num(self.last)
        capital=self.cash+value.sum()
        self.nav.append((t,capital,value.sum()/capital,(self.qty>1e-10).sum()))
        if terminal:return
        if todo is not None:
            self.deferred[:] = np.nan
            missing = ~ok & ((todo>1e-10)|(self.qty>1e-10))
            self.deferred[missing] = todo[missing]
            diff=capital*todo-value
        else:
            retry=ok & np.isfinite(self.deferred)
            if not retry.any():return
            diff=np.zeros_like(value)
            diff[retry]=capital*self.deferred[retry]-value[retry]
            self.deferred[retry]=np.nan
        sells=np.flatnonzero(ok & (diff < -0.0001))
        for j in sells:
            amount=min(-diff[j],value[j]); charge=1+amount*self.fee
            if self.cash+amount<charge:
                continue
            self.qty[j]-=amount/price[j];self.cash+=amount-charge
            self.orders.append((t,j,-amount/price[j],price[j],charge))
        buy=np.flatnonzero(ok & (diff>0.0001))
        if self.cash>len(buy) and len(buy):
            factor=min(1.,(self.cash-len(buy))/(diff[buy].sum()*(1+self.fee)))
            for j in buy:
                amount=diff[j]*factor; charge=1+amount*self.fee
                self.qty[j]+=amount/price[j];self.cash-=amount+charge
                self.orders.append((t,j,amount/price[j],price[j],charge))
        self.qty[np.abs(self.qty)<1e-12]=0
        assert self.cash>=-1e-6 and np.min(self.qty)>=-1e-8, (t,self.cash,np.min(self.qty))
