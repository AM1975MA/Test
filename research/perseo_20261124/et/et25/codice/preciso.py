"""Lavoro esplicito sulle righe per proiezioni quasi collineari. Stesso estimatore."""
import numpy as np
DT=np.longdouble
def solve(A,B,k):
    # Eliminazione su sistema simmetrico definito positivo.
    A=A.copy()+np.eye(len(A),dtype=DT)*DT(k);B=B.copy()
    for i in range(len(A)):
        assert A[i,i]>0
        ratio=A[i+1:,i,None]/A[i,i]
        A[i+1:,i:]-=ratio*A[i,i:]
        B[i+1:]-=ratio*B[i]
    for i in reversed(range(len(A))):
        B[i]=(B[i]-A[i,i+1:]@B[i+1:])/A[i,i]
    return B
def direct(X,Y,Xo,w=False):
    assert np.finfo(DT).eps<1.e-18
    order=np.r_[0:17,36:45,17:36] if w else np.arange(36)
    X=X[:,order].astype(DT);Y=Y.astype(DT);Xo=Xo[:,order].astype(DT)
    mu=X.mean(0);bar=Y.mean(0);sd=np.maximum(X.std(0),DT('1e-6'))
    Z=(X-mu)/sd;Zo=(Xo-mu)/sd
    n=len(Z);r=X.shape[1]-19
    C=Z[:,:r];N=Z[:,r:];Co=Zo[:,:r]
    Q=C.T@C/n
    b=solve(Q,C.T@(Y-bar)/n,1)
    p=solve(Q,C.T@N/n,'1.e-8')
    E=N-C@p
    dev=np.maximum(E.std(0),DT('1e-6'))
    E=E/dev
    raw=(Zo[:,r:]-Co@p)/dev
    err=Y-bar-C@b
    base=bar+Co@b
    full=[base];limited=[base]
    for i,j in [(0,4),(4,11),(11,14),(14,19),(0,19)]:
        R=E[:,i:j]
        weights=solve(R.T@R/n,R.T@err/n,j-i)
        full.append(base+raw[:,i:j]@weights)
        limited.append(base+np.clip(raw[:,i:j],-5,5)@weights)
    full.append(bar+Zo@solve(Z.T@Z/n,Z.T@(Y-bar)/n,1))
    f=np.stack(full,1).astype(float);g=np.stack(limited,1).astype(float)
    for z in [f,g]:z[:,:,0]=np.clip(z[:,:,0],.01,.99)
    return f,g,raw.astype(float)
