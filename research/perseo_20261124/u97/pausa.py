"""Ticker-specific, walk-forward learning on pullbacks and compressions."""
from pathlib import Path
import sys
import numpy as np
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'u96'/'prime_prove'))
from fasi import FEATURES, H

EXCLUDE = {
    'personale': (),
    'senza_curva': ('curve21','curve63'),
    'senza_cuspide': ('drop_to_trough','rebound_speed'),
    'senza_volume': ('signed_volume',),
}

def pause_state(close,t,vol,dip):
    window=close[t-10:t]
    narrow=(np.max(window,axis=0)/np.min(window,axis=0)-1 <= 1.5*vol)
    quiet=np.abs(close[t-1]/close[t-6]-1)<=.5*vol
    return dip | (narrow & quiet)

def targets(opening, t, ceiling, vol):
    path=opening[t+1:t+H+1]
    change=path/opening[t]-1
    down=change<=-np.maximum(.05,1.3*vol)
    up=change>=np.maximum(.03,.9*vol)
    above=path>ceiling
    confirmed=above[1:] & above[:-1]
    first_break=np.where(confirmed.any(0),confirmed.argmax(0)+1,H+1)
    first_down=np.where(down.any(0),down.argmax(0),H+1)
    first_up=np.where(up.any(0),up.argmax(0),H+1)
    restart=(first_break<H) & (first_break<first_down) & (change[-1]>=.01)
    failure=(first_down<first_up) & ~restart
    label=np.select([restart,failure],[0,1],default=2)
    valid=np.isfinite(change).all(0) & np.isfinite(ceiling)
    return valid,np.column_stack([np.clip(change[-1],-.25,.25),np.eye(3)[label]]),label

class PauseModel:
    def __init__(self,n):
        k=len(FEATURES)
        self.gram=np.zeros((n,k,k))
        self.rhs=np.zeros((n,k,4)); self.n=np.zeros(n,int)
        self.params={}
    def add(self,x,y,mask):
        a,b=x[mask],y[mask]
        self.gram[mask]+=a[:,:,None]*a[:,None,:]
        self.rhs[mask]+=a[:,:,None]*b[:,None,:]
        self.n[mask]+=1
    def fit(self):
        for name,drop in EXCLUDE.items():
            idx=np.array([i for i,f in enumerate(FEATURES) if f not in drop])
            gram=self.gram[:,idx][:,:,idx];rhs=self.rhs[:,idx]
            pen=24*np.eye(len(idx));pen[0,0]=2.4
            pool=np.linalg.solve(gram.sum(0)+pen,rhs.sum(0))
            coef=np.linalg.solve(gram+pen,rhs+pen@pool)
            self.params[name]=(idx,coef)
        counts=self.rhs[:,0,1:]
        prior=(counts.sum(0)+1)/(counts.sum()+3)
        self.prior=(counts+12*prior)/(self.n[:,None]+12)
        self.nfit=self.n.copy()
    def predict(self,x,mode):
        idx,coef=self.params[mode]
        z=np.einsum('ij,ijk->ik',x[:,idx],coef)
        probs=z[:,1:].clip(1e-6,1)
        return np.column_stack([z[:,0],probs/probs.sum(1,keepdims=True)])

def update_gates(close,t,previous,mlprevious,signal,condition,prior):
    last=close[t-1]; past=close[t-22:t-1]
    below=last<np.min(past,axis=0);above=last>np.max(past,axis=0)
    sell=condition & (signal[:,0]<-.0032) & (signal[:,2]>signal[:,1]) & (signal[:,2]>prior[:,1])
    buy=condition & (signal[:,0]>.0032) & (signal[:,1]>signal[:,2]) & (signal[:,1]>prior[:,0])
    simple=np.select([below,above],[False,True],default=previous).astype(bool)
    ml=np.select([below,above,sell,buy],[False,True,False,True],default=mlprevious).astype(bool)
    return simple,ml
