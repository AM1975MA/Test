"""F21. Indicatori osservabili e apprendimento annidato, senza condizioni di calendario."""
import numpy as np
import pandas as pd
from criteri import eta,mature
NUOVE='SMFCTVAP'
def misure(e):
    op=e['op'].astype(float);ok=e['ok'].astype(bool)&(op>0)&np.isfinite(op)
    bm=int(e['bm'])
    p=pd.DataFrame(np.where(ok,op,np.nan)).shift(1)
    r21=(p/p.shift(21)-1).values
    r5=(p/p.shift(5)-1).values
    sd=(p/p.shift(1)-1).rolling(21,min_periods=21).std(ddof=0).values
    valido=np.isfinite(sd)
    incerto=(~valido)|(r21<=0)|(sd>.025)|(~valido[:,bm,None])|(r21[:,bm,None]<=0)
    accel=valido&(r21>=.10)&(r5>5*r21/21)
    banda=np.where(valido,(3*sd).clip(.065,.13),.09)
    return banda,incerto,accel
def regimi(ids,w,q,mo,bm,incerto,accel):
    reset=np.ones(len(w),bool)
    reset[1:]=np.logical_or.reduce([(a[1:]!=a[:-1]).any(axis=1) for a in (ids,w,q)])
    reset[mo]=True
    data=np.maximum.accumulate(np.arange(len(w))*reset)[:,None]
    N=incerto.shape[1];j=np.minimum(ids,N-1)
    esposto=(ids<N)&(ids!=bm)&incerto[data,j]
    return esposto,esposto&~accel[data,j]
def seleziona(mo,vs,rif,solo_media=False):
    r=np.stack([np.diff(np.log(v[mo])) for v in vs],axis=1)
    f=np.diff(np.log(rif[mo]))[:,None]
    fermo=eta(rif)[np.maximum(0,mo[:-1]-1)]>=63
    stallo=np.stack([eta(v)[mo[1:]]>=63 for v in vs],axis=1)
    ut=r if solo_media else r-2*np.maximum(-r-.03,0)-np.where(f>=np.log(1.1),np.maximum(f-r,0),0)-.005*stallo
    score=np.full_like(r,np.nan);pick=np.zeros(len(r),int);nobs=np.zeros_like(pick)
    for t in range(len(r)):
        j=mature(t,mo,mo[t])[-30:]
        nobs[t]=len(j)
        if len(j)<12:continue
        wt=np.exp2((j-t)/12.)*np.where(fermo[j]==fermo[t],2.,1.)
        score[t]=np.average(ut[j],weights=wt,axis=0)
        pick[t]=np.flatnonzero(score[t]>=score[t].max()-1.e-12)[0]
    return dict(pick=pick,score=score,nobs=nobs)
