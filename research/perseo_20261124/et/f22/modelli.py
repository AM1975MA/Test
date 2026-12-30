"""F22. Previsioni per due quote e tre funzioni obiettivo, sempre su soli mesi precedenti."""
import numpy as np
from criteri import eta
NUOVE='MBNFRTQP'
def features(e,z):
    h,k,a,b,p,va,vb,cash,gain=z
    a,b,h,k=map(int,(a,b,h,k))
    op=e['op'];bm=int(e['bm'])
    def ret(j,r):
        return op[h-1,j]/op[h-r-1,j]-1 if h>r and e['ok'][h-r-1,j] and e['ok'][h-1,j] else 0.
    x=[1.,va/p,vb/p,cash/p,gain/.15]
    for j in (a,b):
        vol=e['med'][k,j]*e['pc'][k,j]
        x.append(np.log10(1+max(0.,vol)/p)-2.)
    for r,s in [(1,.02),(5,.04),(21,.08),(63,.15)]:
        u,v,w=ret(a,r),ret(b,r),ret(bm,r)
        x.extend((u/s,v/s,(u-v)/s,w/s))
    return np.clip(x,-3.,3.)

def stato(e,z,age,bp):
    h,k,a,b=map(int,z[:4]);bm=int(e['bm']);op=e['op']
    cost=2*bp/1.e4+2/min(z[5],z[6])
    stall=bool(h and age[h-1]>=63)
    ok=h>21 and all(e['ok'][h-1-u,j] and op[h-1-u,j]>0 for j in (a,b,bm) for u in (0,5,21))
    quiet=acc=False;spread=0.;calma_m=calma_d=False
    if ok:
        def r(j,u):return op[h-1,j]/op[h-u-1,j]-1
        b5,b21=r(b,5),r(b,21);spread=b5-r(a,5)
        calma_m=abs(r(bm,21))<=.03;calma_d=abs(spread)<=.02
        quiet=calma_m or calma_d
        acc=(b21>=.10 and b5>b21*5/21) or (b5>=.05 and spread>=.03)
    x=np.r_[features(e,z),min(3.,cost/.01),float(quiet),float(stall)]
    return x,np.array([quiet,stall,acc,ok,cost,spread,calma_m,calma_d],float)
def esiti(v,rami,k,prev):
    # Il saldo iniziale del ramo coincide con v[k]. L'età incorpora anche la storia pregressa.
    assert rami.shape==(3,11)
    assert np.array_equal(v[k:k+11],rami[0])
    diff=(rami[1:]-rami[0])/prev
    net=diff[:,-1];rise=net+.5*np.minimum(0.,diff[:,[1,3,5]].min(1))
    stall=np.array([(eta(np.r_[v[:k],p])[-10:]>=63).sum() for p in rami])
    return np.r_[net,rise,rise-.001*(stall[1:]-stall[0])]
def stima(z,x,y,mo,limit=82):
    n=len(z);h,k=z[:,:2].astype(int).T
    assert (np.diff(k)>0).all() and np.isfinite(x).all()
    mesi=np.searchsorted(mo,h,'right')-1
    count=np.zeros((limit,3),int);choice=np.zeros((limit,6),int)
    coef=np.zeros((limit,x.shape[1],6));pred=np.full((n,6),np.nan)
    test=np.full((n,4,6),np.nan)
    for t,first in enumerate(mo[:limit]):
        tr=np.flatnonzero((k+15<=first)&np.isfinite(y).all(1))
        va=tr[np.isfinite(test[tr,0,0])]
        count[t]=[len(tr),len(va),k[tr[-1]]+10 if len(tr) else -1]
        if len(tr)<12:continue
        if len(va)>=8:
            j=va[-48:]
            err=np.mean((test[j]-y[j,None,:])**2,axis=0)
            choice[t]=err.argmin(axis=0)
        X=x[tr];Y=y[tr]
        B=np.zeros((4,x.shape[1],6));B[0,0]=Y.mean(0)
        for j,r in enumerate([10.,100.,30.],1):
            wt=np.ones(len(tr)) if j!=3 else np.exp2((k[tr]-first)/126.)
            H=X.T*wt
            B[j]=np.linalg.solve(H@X+np.diag([0.]+[r]*(X.shape[1]-1)),H@Y)
        coef[t]=B.transpose(0,2,1)[choice[t],np.arange(6)].T
        for i in np.flatnonzero(mesi==t):
            test[i]=x[i]@B;pred[i]=x[i]@coef[t]
    return dict(count=count,choice=choice,coef=coef,pred=pred,test=test)
def scegli(n,st,p):
    quiet,stall,acc,ok,cost,spread=st[:6]
    if not ok:return 1.
    if n=='M':return .5 if quiet else 1.
    if n=='B':return 1. if not quiet or spread>2*cost else (.5 if spread>cost else 0.)
    if not np.isfinite(p).all():return 1.
    if n in 'TQP' and acc:return 1.
    if n=='Q' and not quiet:return 1.
    if n=='P' and not (quiet or stall):return 1.
    i=0 if n in 'NF' else (4 if n=='P' else 2)
    a,b=p[i:i+2]
    if i and p[0]<=0:a=-np.inf
    if n=='N' or (i and p[1]<=0):b=-np.inf
    if max(a,b)<=1.e-12:return 1.
    return .5 if b>=a-1.e-12 else 0.
def politica(e,name,month,model,bp,age,registri=None):
    def calcola(z):
        t=month[int(z[0])]
        x,st=stato(e,z,age,bp)
        p=x@model['coef'][t] if model['count'][t,0]>=12 else np.full(6,np.nan)
        q=scegli(name,st,p)
        if registri is not None:registri.append((*z,q,*st[:6],*p,*st[6:]))
        return q
    return calcola
