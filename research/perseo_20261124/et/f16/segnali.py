"""F16. Stime settimanali e validazione cronologica dei ritardi."""
import numpy as np
from criteri import tempo,mature,eta
V=list("Zhabodervx")
SC=list("NLCP")
NUOVE=V[2:]+SC
def obiettivo(Z,h):
    y=np.full((len(h),2),np.nan)
    ok=h+22<len(Z)
    b=h[ok]+1
    loss=1.-Z[b[:,None]+np.arange(1,22)].min(1)/Z[b]
    y[ok,0]=(loss>=.03)
    y[ok,1]=np.where(loss>=.03,loss,np.nan)
    return y
def fit(Z,h,x):
    n=len(h);assert h[-1]<len(Z)
    y=obiettivo(Z,h)
    p=np.full((n,4,2),np.nan)
    base=np.full((n,2),np.nan);pred=base.copy()
    sel=np.full((n,2),-1);nv=np.zeros((n,2),int)
    cnt=np.searchsorted(h+22,h-5,'right')
    for j,b in enumerate(h):
        c=cnt[j]
        if c<26:continue
        assert h[c-1]+22<=b-5
        diff=(x[:c]-x[j])**2
        a=diff[:,:15].mean(1);t=.5*(a+diff[:,15:].mean(1))
        sim=np.exp2(-2*np.array([a,a,t,t]))
        sim[1::2]*=np.exp2((np.arange(c)-j)/26.)
        for k in range(2):
            used=np.isfinite(y[:c,k])
            if not used.any():
                # Nessun evento osservato. Probabilità zero, limite inferiore per la gravità.
                assert k==1
                base[j,k]=pred[j,k]=p[j,:,k]=.03
                continue
            u=y[:c,k][used];w=sim[:,used];av=base[j,k]=u.mean()
            p[j,:,k]=(w@u+4*av)/(w.sum(1)+4)
            valid=np.flatnonzero(used&np.isfinite(p[:c,0,k]))[-52:];nv[j,k]=len(valid)
            if len(valid)<13:pred[j,k]=p[j,:,k].mean()
            else:
                cost=np.mean((p[valid,:,k]-y[valid,k,None])**2,axis=0)
                sel[j,k]=np.flatnonzero(cost<=cost.min()+1e-12)[0]
                pred[j,k]=p[j,sel[j,k],k]
    return dict(h=h,x=x,p=p,pred=pred,base=base,n=cnt,nval=nv,sel=sel)
def crea(z,old,q):
    p,b=z['pred'],z['base'];x=z['x'];ph,bh=old['pred'],old['base']
    r=p[:,0]>b[:,0]+1e-12;v=r&(p.prod(1)>b.prod(1)+1e-12)
    rec=((x[:,0]>0)&(ph[:,3]>=bh[:,3]-1.e-12))|((x[:,10]>0)&(ph[:,4]>bh[:,4]+1.e-12))
    idx=np.searchsorted(z['h'],np.arange(len(q)),'right')-1
    out={}
    for k,signal in zip("rvx",(r,v,v&~rec)):
        hit=(idx>=0)&signal[idx]&(q.sum(1)==1)&(q[:,1]>=.25)
        a=q.copy();a[hit,1]-=.25;out[k]=a
    return out
def vota(y,H,times):
    # y[ritardo,regola,giorno]. Lo scarto è già al netto della sensibilità di Z.
    R=np.diff(np.log(y[:,:,times]),axis=2).transpose(2,1,0)
    r=R[:,:,0];d=R-R[:,:1,:];d=d[:,:,1]-d[:,:,0]
    neg=np.array([eta(v)[times[1:]]>=63 for v in y[0]]).T
    hr=np.diff(np.log(H[times]));forte=H[times[1:]]/H[times[:-1]]>=1.1
    ordin=np.where(forte[:,None],0.,r+.5*np.minimum(0.,r)-.01*neg)
    util=ordin-2*forte[:,None]*np.maximum(0.,np.maximum(r[:,0],hr)[:,None]-r)
    res=[];log=[];ww=[]
    fct=np.full((len(r),len(V),2),np.nan);pred=np.full_like(d,np.nan);sel=np.full(d.shape,-1)
    for t,b in enumerate(times[:-1]):
        k=mature(t,times,b);f=k[forte[k]]
        w0=np.zeros(82)
        if len(k):
            assert times[k[-1]+1]<=b-5
            w0[k]=tempo(k)
            recent=np.exp2((k-k[-1])/6.)
            fct[t,:,0]=d[k].mean(0);fct[t,:,1]=recent@d[k]/recent.sum()
            a=k[np.isfinite(fct[k,0,0])][-24:]
            if len(a)<6:pred[t]=fct[t].mean(1)
            else:
                err=((fct[a]-d[a,:,None])**2).mean(0)
                sel[t]=(err[:,1]+1e-12<err[:,0]).astype(int)
                pred[t]=fct[t,np.arange(len(V)),sel[t]]
        ok=(R[f]-R[f,:1,:]).sum(0)>=np.log(.99)-1e-12
        score=w0[k]@util[k];gap=np.nan_to_num(pred[t])
        adj=score+np.minimum(gap,0)-.5*abs(gap)
        def pick(u,eligible=True):
            scores=np.where(eligible,u,-np.inf)
            if len(k)<12 or len(f)<2:return 0
            return np.flatnonzero(scores>=scores.max()-1.e-12)[0]
        res.append((pick(score),pick(adj),pick(score,ok[:,0]),pick(adj,ok.all(1))))
        log.append(np.r_[len(k),times[k[-1]+1] if len(k) else -1,len(f),score,adj,ok[:,0],ok.all(1)]);ww.append(w0)
    return dict(scelte=np.array(res),voti=np.array(log),pesi=np.array(ww),ritardo=pred,modelli=fct,memoria=sel,esito=d)
