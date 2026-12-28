"""W31B. Regressione per singolo ETF. Taglio esplicito sui prezzi di apertura."""
import numpy as np,pandas as pd
extra='FUORI META5 ATTENDI COSTO CONCORDI GAMBA NUOVI DEBOLI'.split()
def stima(z,l,o,ap,end):
    keep=z['keep'];cc=len(keep);k=np.flatnonzero(keep)
    ids=z['BP_ids'][:end];ds=pd.DatetimeIndex(z['dates'])
    week=np.r_[True,np.diff(ds.isocalendar().week.to_numpy(int))!=0][:end]
    ix=np.flatnonzero(week|np.r_[True,(ids[1:]!=ids[:-1]).any(1)])
    wk=np.flatnonzero(week[ix]);ti=ix[wk]
    h=ix+o-1;loc=np.full(cc+2,-1);loc[k]=np.arange(len(k))
    curr=l[h[:,None],k]
    a,b,c=[curr-l[(h-i)[:,None],k] for i in [5,21,63]]
    hist=np.diff(l[h[:,None,None]-np.arange(21,-1,-1)[None,:,None],k[None,None,:]],axis=1)
    sigma=np.nanstd(hist,axis=1,ddof=1)
    broad=np.nanmean(np.where(np.isfinite(b),b>0,np.nan),axis=1)
    med=np.nanmedian(b,axis=1)
    X=np.stack([a/.03,b/.06,c/.12,sigma/.02,np.broadcast_to((broad[:,None]-.5)*3,b.shape),np.broadcast_to(med[:,None]/.06,b.shape)],axis=-1)
    X=np.clip(X,-4,4);ok=np.isfinite(X).all(2)&(np.isfinite(hist).sum(1)>=14)
    X=np.where(ok[:,:,None],X,0.)
    # Conservare le vere previsioni emesse in ogni mese, senza adeguamenti retrospettivi.
    used=0;history=[];valid=[];audit=[];pred={};res=np.full((len(ix),2),np.nan)
    beta_trace=[]
    for start,finish in zip(z['mo'][:-1],z['mo'][1:]):
        if finish>end:break
        while used<len(ti) and ti[used]+10<=start:
            t=ti[used];r=wk[used];used+=1
            y=np.log(ap[t+5,k]/ap[t,k]);good=ok[r]&np.isfinite(y)
            if good.sum()<10:continue
            u=X[r,good];y=y[good]
            history.append(np.c_[u,y].mean(0).tolist()+list((u.T@np.c_[u,y]/len(u)).ravel()))
            if r in pred:valid.append(((pred[r][good]-y[:,None])**2).mean(0))
        if len(history)<26:continue
        mu=np.mean(history,axis=0);center=mu[:7];G=mu[7:].reshape(6,7)-np.outer(center[:6],center)
        co=np.stack([np.linalg.solve(G[:,:6]+np.eye(6)*lam,G[:,6]) for lam in [.1,1.,10.]]+[np.zeros(6)])
        sel=np.mean(valid[-52:],axis=0).argmin() if len(valid)>=13 else 1
        audit.append([start,len(history),ti[used-1]+5,min(52,len(valid)),sel])
        beta_trace.append(np.r_[center,co.ravel()])
        for r in np.flatnonzero((ix>=start)&(ix<finish)):
            p=(X[r]-center[:6])@co.T+center[6]
            if week[ix[r]]:pred[r]=p
            a0=loc[ids[ix[r]]];res[r]=np.where((a0>=0)&ok[r,a0],p[a0,sel],np.nan)
    ff=ix.searchsorted(np.arange(end),'right')-1
    mom=b[np.arange(len(ix))[:,None],loc[ids[ix]]]
    return dict(pre5=res[ff],mom=mom[ff],date5=ix,fit5=np.array(audit),beta5=np.array(beta_trace))
def proposte(pl,pr,forecast):
    ids,w=pl[:2];end=len(pr['pre5']);n=len(ids)
    def ext(v):return np.pad(v,[(0,n-end)]+[(0,0)]*(v.ndim-1),constant_values=False)
    negative=ext(pr['pre5']<=0);act=w>0
    def tutti(a):return (a|~act).all(1)&act.any(1)
    veto=tutti(negative)
    high=tutti(ext(pr['pre5']<np.log(.9965)))
    debole=tutti(ext(pr['mom']<0))
    def plan(x):return (ids,x,*pl[2:])
    def cap(x,cut=1.):return plan(w*(1.-cut*x[:,None]))
    # Sospendere la richiesta di aprire un nuovo titolo finché non migliora.
    new=w.copy()
    for i in np.flatnonzero((negative&act).any(1)):
        prior=((ids[i,:,None]==ids[i-1,None,:])*new[i-1,None,:]).sum(1) if i else np.zeros(2)
        new[i,negative[i]&(prior==0)]=0.
    ans=[cap(veto),cap(veto,.5),pl,cap(high),cap(veto&(forecast<=0)),plan(w*(1.-.5*negative)),plan(new),cap(veto&debole)]
    return dict(zip(extra,ans)),veto
