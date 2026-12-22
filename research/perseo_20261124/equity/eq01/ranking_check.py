"""Verifica di causalità su dati sintetici, senza calcolare rendimenti di portafoglio."""
from ranking import build,compare,np,pd

dates=pd.bdate_range('2020-01-02','2026-11-02')
rng=np.random.default_rng(42)
N=54
names=pd.Index([f'S{i:03d}' for i in range(N)])
sector=np.array([f'F{i%6}' for i in range(N)])
c=np.exp(rng.normal(0,.01,(len(dates),N+1)).cumsum(0))
op=c*np.exp(rng.normal(0,.003,c.shape))
arrays=(op,np.maximum(op,c)[:,:-1],np.minimum(op,c)[:,:-1],c,np.ones_like(c[:,:-1]))
full,audit,log=build(dates,names,sector,*arrays)
t=full['ix'][18]+1
prefix_arrays=[a[:t].copy() for a in arrays]
for a in prefix_arrays:
    a[-1]*=rng.uniform(.5,1.5,size=a.shape[1])
prefix,_,_=build(dates[:t],names,sector,*prefix_arrays)
compare(full,prefix,t)
assert log.f7_n.max()>=12 and len(log)>0
assert (log.last_m6<log.known).all() and (log.last_m45<log.known).all()

# Confronto indipendente della stima M5 con l'enumerazione esplicita di
# tutte le coppie. Il secondo insieme contiene un ex aequo al secondo posto.
from scipy.special import logsumexp
from scipy.optimize import minimize
from ranking_m6 import train, LAMBDA

cases=[(rng.normal(size=(11,5)),rng.normal(size=11)),
       (rng.normal(size=(18,5)),np.r_[8.,7.,7.,rng.uniform(size=15)])]
b=train([cases])[:,0]
def brute(beta):
    loss=0.
    grad=np.zeros_like(beta)
    for X,y in cases:
        i,j=np.triu_indices(len(y),1)
        P=X[i]+X[j]
        score=P@beta
        logsum=logsumexp(score)
        max_pair=y[i]+y[j]==np.max(y[i]+y[j])
        loss+=logsum-score[max_pair].mean()
        grad+=P.T@np.exp(score-logsum)-P[max_pair].mean(0)
    return loss/len(cases)+.5*LAMBDA*(beta@beta),grad/len(cases)+LAMBDA*beta

ref=minimize(brute,np.zeros(5),jac=True,method='L-BFGS-B',
             options=dict(maxiter=60,ftol=1e-10,gtol=1e-6,maxls=40))
np.testing.assert_allclose(ref.x,b,rtol=0,atol=1e-9)
print('M5 verificato sulle coppie esplicite, inclusa parità')
