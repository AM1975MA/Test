"""Stima mensile della differenza netta di patrimonio da rami di O già maturi."""
import numpy as np
from scelta25 import vettore
def apprendi(eventi,mo):
    n=len(eventi)
    h=np.array([r['h'] for r in eventi],int);k=np.array([r['k'] for r in eventi],int)
    x=np.c_[np.ones(n),np.array([vettore(r) for r in eventi]).reshape(-1,11)]
    y=np.array([r['y'] for r in eventi]).reshape(-1,3)
    assert np.isfinite(y).all() and (np.diff(k)>0).all()
    nt=len(mo)-1;count=np.zeros((nt,3),int);pick=np.zeros(nt,int)
    B=np.zeros((nt,12,3));se=np.zeros((nt,3));pred=np.full((n,3,3),np.nan)
    for t,first in enumerate(mo[:-1]):
        tr=np.flatnonzero(k+26+5<=first)
        va=tr[np.isfinite(pred[tr,0,0])][-48:]
        count[t]=len(tr),len(va),k[tr[-1]]+26 if len(tr) else -1
        if len(tr)<12:continue
        if len(va)>=8:pick[t]=np.mean((pred[va]-y[va,None,:])**2,axis=(0,2)).argmin()
        se[t]=y[tr].std(0,ddof=1)/np.sqrt(len(tr))
        coef=np.zeros((3,12,3));coef[0,0]=y[tr].mean(0)
        X=x[tr]
        for j,pen in enumerate([1.,10.],1):
            coef[j]=np.linalg.solve(X.T@X+np.diag([0.]+[pen]*11),X.T@y[tr])
        B[t]=coef[pick[t]]
        now=np.where((h>=first)&(h<mo[t+1]))[0]
        if len(now):pred[now]=(x[now]@coef).transpose(1,0,2)
    return dict(B=B,se=se,pick=pick,count=count),pred

def controlla(events,mo,model):
    for limit in [24,36,47,48,60,72]:
        old=[r for r in events if r['k']+26<=mo[limit]]
        other,_=apprendi(old,mo[:limit+1])
        for k,x in other.items():np.testing.assert_allclose(x,model[k][:limit],atol=1.e-10,rtol=0.)
