"""HF07 • pure two-position weight adjustment. All prices must be known before execution."""
import numpy as np

EPS=1.e-12
METHODS=['Vol','Stabilita','Insieme','Neutro','Insieme5']
def sign(x):
    return int(np.sign(x)) if abs(x)>EPS else 0

def indicators(x):
    """Last 64 valid closes, chronological. All scores are lower-is-better."""
    x=np.asarray(x,float)
    if x.ndim!=1: raise ValueError('Expected one vector of closes')
    z=x[np.isfinite(x)&(x>0)][-64:]
    if len(z)<64:return None
    vol=np.std(z[-21:]/z[-22:-1]-1,ddof=1)
    f={}
    for n in (21,63):
        prices=z[-n-1:]
        path=np.log(prices/prices[0])
        r=np.diff(path)
        scale=max(np.std(r,ddof=1)*np.sqrt(n),1.e-8)
        error=path-path[-1]*np.arange(n+1)/n
        decline=np.maximum.accumulate(path)-path
        duration=np.arange(n+1)-np.maximum.accumulate(np.where(decline==0,np.arange(n+1),0))
        f['trend'+str(n)]=np.sqrt(np.mean(error[1:]**2))/scale
        f['draw'+str(n)]=np.sqrt(np.mean(decline[1:]**2))/scale
        f['time'+str(n)]=duration.max()/n
        if abs(r).sum()==0:return None
        f['top3_'+str(n)]=np.sort(abs(r))[-3:].sum()/abs(r).sum()
    return dict(vol21=vol,**f)

def target(w,vote,step=.10):
    if not vote or abs(w-.5)<=EPS or w<=EPS or w>=1-EPS:return w
    lo,hi=(.5,.75) if w>.5 else (.25,.5)
    return float(np.clip(w+step*vote,lo,hi))

def decision(weight_a,closes_a,closes_b):
    """Weight within the active pair, not the full account. Returns all ablations for audit."""
    w=float(weight_a)
    if not 0<=w<=1:raise ValueError('Weight outside [0,1]')
    a,b=indicators(closes_a),indicators(closes_b)
    valid=a is not None and b is not None
    votes={k:sign(b[k]-a[k]) for k in a} if valid else {}
    vol=votes.pop('vol21',0)
    stability=sign(sum(votes.values()))
    agree=vol if vol==stability else 0
    neutral=.5*(target(w,1)+target(w,-1)) if agree else w
    row=dict(available=valid,UNICA=w,vol_vote=vol,quality_vote=stability,
             agreement=agree,quality_a=list(votes.values()).count(1),quality_b=list(votes.values()).count(-1),
             Vol=target(w,vol),Stabilita=target(w,stability),Insieme=target(w,agree),
             Neutro=neutral,Insieme5=target(w,agree,.05))
    for label,info in [('a',a),('b',b)]:
        if info:row.update({label+'_'+k:v for k,v in info.items()})
    return row

def integrate(plan_a,plan_b,closes_a,closes_b):
    """Drop-in research rule. Input is UNICA's two allocations after the reserve adjustment."""
    if min(plan_a,plan_b)<0 or plan_a+plan_b>1+EPS:raise ValueError('Invalid plan')
    if min(plan_a,plan_b)<=EPS:return plan_a,plan_b
    total=plan_a+plan_b
    w=decision(plan_a/total,closes_a,closes_b)['Insieme']
    if abs(w-plan_a/total)<=EPS:return plan_a,plan_b
    return total*w,total*(1-w)
