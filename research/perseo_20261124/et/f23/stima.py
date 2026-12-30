"""F23. Selezione interna solo su previsioni emesse in avanti con esiti già maturi."""
import numpy as np
Q=np.arange(5)/4
R=np.array([5,10,21,42,63])
def matrice(x,j):
    if j==0:return x[...,:26]
    if j in (1,2):return x[...,:35]
    if j==4:return np.concatenate((x[...,:26],x[...,35:38]),axis=-1)
    return x[...,:38]
def distanze(x,train):
    # Indicatori F22, A e C in scale già fissate. Peso complessivo confrontabile ai blocchi extra.
    return ((x[...,None,:]-train)**2).mean(-1)
def pesi(ds,j):
    if j==0:return np.ones_like(ds)/ds.shape[-1]
    z=-ds*(1. if j==1 else 4.)
    w=np.exp(z-z.max(axis=-1,keepdims=True))
    return w/w.sum(axis=-1,keepdims=True)
def pick(errors,truth,ids,default=0):
    # ids contiene esclusivamente esiti noti al primo giorno del mese.
    val=ids[np.isfinite(errors[ids,0,4])][-48:]
    if len(val)<8:return default
    loss=((errors[val,:,1:]-truth[val,None,1:])**2).mean((0,2))
    return int(loss.argmin())
def ridge(x,y):
    # Penalità 10 e 100. Intercetta libera.
    xt=x.T;u=xt@x;v=xt@y
    return np.stack([np.linalg.solve(u+np.diag(np.r_[0.,np.full(x.shape[1]-1,p)]),v) for p in (10.,100.)])
def quant(w,yy):
    s=np.argsort(yy,kind='stable')
    return yy[s][np.minimum(np.searchsorted(np.cumsum(w[s]),[.05,.25,.5,.75,.95]),len(s)-1)]
def fit(z,x,y,mo,limit=82):
    n=len(z);k=z[:,1].astype(int)
    period=np.searchsorted(mo,z[:,0],side='right')-1
    assert np.isfinite(x).all() and (np.diff(k)>0).all()
    # I rami nel file hanno forma evento × orizzonte × quota.
    def blank(*args):return np.full(args,np.nan)
    count=np.zeros((limit,5),int);choice=np.full((limit,6),-1,int)
    km=np.full((limit,5),-1,int);direct=blank(n,5,3,5);cx=blank(n,5,3,5)
    mix=blank(n,3,5);pred=blank(n,6,5);mean=blank(n,5)
    phase=blank(n,5,5);bounds=blank(n,5,5);se=blank(limit,5)
    stats=blank(n,3,5,4);coefs=np.zeros((limit,2,x.shape[1],5))
    # Distanze ad uso dei soli indici maturi. Nessun termine futuro nella normalizzazione.
    X=[matrice(x,j) for j in range(5)]
    d={j:distanze(X[j],X[j]) for j in [2,3,4]}
    for t,first in enumerate(mo[:limit]):
        now=np.where(period==t)[0]
        ready=[np.where((k+r+5<=first)&np.isfinite(y[:,i,:]).all(1))[0] for i,r in enumerate(R)]
        count[t]=list(map(len,ready))
        ii=ready[2]
        for l,jj in enumerate(ready):
            if len(jj)<12:continue
            val=y[jj,l]
            a=km[t,l]=pick(cx[:,l],y[:,l],jj)
            if len(now):
                ds=d[3][np.ix_(now,jj)]
                pp=cx[now,l]=np.stack([pesi(ds,b)@val for b in range(3)],axis=1)
                phase[now,l]=pp[:,a]
        if len(ii)<12:continue
        Y=y[ii,2];avg=Y.mean(0)
        se[t]=(Y-Y[:,-1:]).std(0,ddof=1)/np.sqrt(len(ii))
        for j in range(5):
            best=choice[t,j]=pick(direct[:,j],y[:,2],ii)
            if j<2:
                C=ridge(X[j][ii],Y)
                if best:coefs[t,j,:len(C[0])]=C[best-1]
                else:coefs[t,j,0]=avg
                if len(now):direct[now,j]=np.concatenate((np.broadcast_to(avg,(len(now),1,5)),(X[j][now]@C).transpose(1,0,2)),axis=1)
            elif len(now):
                ds=d[j][np.ix_(now,ii)]
                weights=[pesi(ds,f) for f in range(3)]
                direct[now,j]=np.stack([w@Y for w in weights],axis=1)
                w=weights[best]
                u=w@(Y>0);v=w@(Y<0)
                g=np.divide(w@np.maximum(0,Y),u,out=np.zeros_like(u),where=u>0)
                loss=np.divide(w@np.maximum(0,-Y),v,out=np.zeros_like(v),where=v>0)
                stats[now,j-2]=np.stack([u,v,g,loss],axis=2)
                assert np.allclose(u*g-v*loss,direct[now,j,best])
                if j==3:
                    for idx,weights_i in zip(now,w):
                        bounds[idx]=np.array([quant(weights_i,r) for r in Y.T])
            pred[now,j]=direct[now,j,best]
        assert choice[t,3]==km[t,2]
        a=choice[t,5]=pick(mix,y[:,2],ii,1)
        if len(now):
            mean[now]=avg
            live=count[t]>=12
            mul=np.array([1.,1.,2.,1.,1.])[live]
            blend=np.average(phase[now][:,live],axis=1,weights=mul)
            mix[now,0]=avg;mix[now,1]=(avg+blend)/2;mix[now,2]=blend
            pred[now,5]=mix[now,a]
    return dict(count=count,pick=choice,km=km,coef=coefs,mean=mean,pred=pred,phase=phase,stats=stats,bounds=bounds,se=se)
def valuta(feat,t,ix,model,y,x):
    if model['count'][t,2]<12:return np.full(5,np.nan)
    if ix<2:return feat@model['coef'][t,ix]
    opts=model['pick'][t]
    if ix==5 and opts[5]==0:return y[:model['count'][t,2],2].mean(0)
    ds=distanze(matrice(feat,ix),matrice(x,ix))
    if ix!=5:
        n=model['count'][t,2]
        return pesi(ds[:n],opts[ix])@y[:n,2]
    values=np.zeros(5);mass=0
    for l,mul in enumerate((1,1,2,1,1)):
        n=model['count'][t,l]
        if n<12:continue
        values+=mul*(pesi(ds[:n],model['km'][t,l])@y[:n,l])
        mass+=mul
    a=opts[5]/2
    return a*(values/mass)+(1.-a)*y[:model['count'][t,2],2].mean(0)
def scegli(st,v,margin=None,grid=False):
    if not np.isfinite(v).all() or not st[3] or st[2] or not (st[0] or st[1]):return 1.
    if not grid:return float(v[-1]>=-1.e-9)
    score=v if margin is None else v-margin
    return Q[np.flatnonzero(score>=score.max()-1.e-9)[-1]]
