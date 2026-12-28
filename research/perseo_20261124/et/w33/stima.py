"""W33. Le funzioni decisionali non ricevono gli esiti delle previsioni correnti."""
import sys, os, numpy as np,pandas as pd,multiprocessing as mp
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'W32'))
import previsioni as prev
from previsioni import aree,gruppi
old=prev.q;p=root/'W33';q=p/'privato'
labels=['perdita','entita','ripresa','tempo','residuo']
def save(tag,df):df.to_csv(p/(tag+'.csv'),index=False,float_format='%.11g')
def outcomes(path):
    # Le colonne sono ETF. Tutte le aperture della finestra devono essere disponibili.
    valid=np.isfinite(path).all(0)&(path>0).all(0)
    r=path[1:]/path[:1]-1
    fall=r[:5]<=-.04
    hit=fall.any(0)
    depth=np.maximum(0,-r.min(0))
    j=fall.argmax(0)
    get=r[j+np.arange(1,6)[:,None],np.arange(len(j))]>=0
    rec=get.any(0);speed=np.where(rec,1+get.argmax(0),6)
    y=np.stack([hit,depth,np.where(hit,rec,np.nan),np.where(hit,speed,np.nan),np.log1p(r[-1])],1)
    y[~valid]=np.nan
    return y
def est(mo,ix,wk,x,ok,ap,k,alt):
    n=x.shape[2];out=np.full(ok.shape+(5,),np.nan);null=out.copy()
    trace=[];betas=[];history=[[] for _ in labels];errors=[[] for _ in labels];pending={}
    wi=np.flatnonzero(wk[ix]);h=0;last=np.zeros(5,int)
    for start,finish in zip(mo,mo[1:]):
        while h<len(wi) and ix[wi[h]]+15<=start:
            r=wi[h];t=ix[r];h+=1
            y=outcomes(ap[t:t+11,k])
            assert t+10<=start-5
            forecasts=pending.pop(r,{})
            for a in range(5):
                good=ok[r]&np.isfinite(y[:,a])
                if good.sum()<(1 if a in (2,3) else 10):continue
                xx=x[r,good];yy=y[good,a];u=np.column_stack([xx,yy]);avg=u.mean(0)
                cov=(xx-avg[:-1]).T@(u-avg) if alt else xx.T@u
                history[a].append((avg,cov/len(xx)));last[a]=t+10
                if a in forecasts:errors[a].append(((forecasts[a][good]-yy[:,None])**2).mean(0))
        for a in range(5):
            H=history[a];E=errors[a]
            if len(H)<26:continue
            mu=np.mean([v for v,c in H],0)
            if alt:
                cov=np.mean([c+np.outer(v[:-1]-mu[:-1],v-mu) for v,c in H],0)
                solve=lambda A,b:np.linalg.lstsq(A,b,rcond=None)[0]
            else:
                cov=np.mean([c for v,c in H],0)-np.outer(mu[:-1],mu)
                solve=np.linalg.solve
            co=np.stack([solve(cov[:,:-1]+np.eye(n)*alpha,cov[:,-1]) for alpha in [.1,1.,10.]]+[np.zeros(n)])
            mse=np.mean(E[-52:],0) if E else np.full(4,np.nan)
            best=mse.argmin() if len(E)>=13 else 1
            trace.append([start,a,len(H),last[a],min(len(E),52),best,*mse]);betas.append(np.r_[mu,co.flatten()])
            for i in np.flatnonzero((ix>=start)&(ix<finish)):
                f=(x[i]-mu[:-1])@co.T+mu[-1]
                if a in (0,2):f=f.clip(0,1)
                if a==1:f=f.clip(0,1)
                if a==3:f=f.clip(1,6)
                if wk[ix[i]]:pending.setdefault(i,{})[a]=f
                out[i,ok[i],a]=f[ok[i],best];null[i,ok[i],a]=mu[-1]
    return out,null,np.array(trace),np.array(betas)
def build(z,L,ap,end,alt=False):
    mo=z['mo'][z['mo']<=end]
    assert mo[-1]==end
    ids=z['BP_ids'][:end];w=z['BP_w'][:end];k=np.flatnonzero(z['keep']);cc=len(z['keep'])
    days=pd.DatetimeIndex(z['dates'][:end]);wk=np.r_[True,np.diff(days.isocalendar().week.to_numpy(int))!=0]
    ix=np.flatnonzero(wk|np.r_[True,(ids[1:]!=ids[:-1]).any(1)])
    loc=np.full(cc+2,-1);loc[k]=np.arange(len(k));jj=loc[ids[ix]]
    def hist(lag):return L[(ix+63-lag)[:,None],k]
    c=hist(0);r2,r5,r21,r63=[c-hist(j) for j in [2,5,21,63]]
    from numpy.lib.stride_tricks import sliding_window_view
    window=sliding_window_view(L,22,axis=0)[(ix+42)[:,None],k]
    rt=np.diff(window,axis=2);vol=np.nanstd(rt,2,ddof=1);down=np.sqrt(np.nanmean(np.minimum(rt,0.)**2,axis=2))
    peak=c-np.nanmax(window,axis=2);valid=np.isfinite(rt).sum(2)>=14
    del window,rt
    def broad(u):return np.nanmean(np.where(np.isfinite(u),u>0,np.nan),1)
    def bcast(u):return np.broadcast_to(u[:,None],c.shape)
    core=np.stack([r5/.03,r21/.06,r63/.12,vol/.02,bcast((broad(r21)-.5)*3),bcast(np.nanmedian(r21,1)/.06)],2).clip(-4,4)
    ok=np.isfinite(core).all(2)&valid
    old10,_,tr10,_=prev.ridge(mo,ix,wk,np.where(ok[:,:,None],core,0),ok,lambda t:np.log(ap[t+10,k]/ap[t,k]),10,alt)
    xx=np.concatenate([core,np.stack([r2/.02,down/.015,peak/.06,bcast((broad(r5)-.5)*3)],2).clip(-4,4)],2)
    ok&=np.isfinite(xx).all(2)
    out,null,tr,beta=est(mo,ix,wk,np.where(ok[:,:,None],xx,0.),ok,ap,k,alt)
    assert (tr[:,0]-tr[:,3]>=5).all()
    mix=.5*(old10+out[:,:,4])
    score=mix-.25*out[:,:,1]
    R=np.arange(len(ix))[:,None]
    def pair(a):return np.where(jj>=0,a[R,jj.clip(min=0)],np.nan)
    f=np.stack([pair(out[:,:,a]) for a in range(5)],2)
    bench=np.stack([pair(null[:,:,a]) for a in range(5)],2)
    both=pair(mix)
    danger=(f[:,:,0]>=.25)&(f[:,:,1]>=.04)&(f[:,:,2]<.50)&(f[:,:,3]>=4)
    active=(w[ix]>0)&danger&(both<np.log(1.0035))
    slot=np.where(active,both-.25*f[:,:,1],np.inf).argmin(1)
    rows=R[:,0]
    outside=active.any(1)[:,None]&(mix>np.log(1.0035))&(mix>both[rows,slot,None]+np.log(1.0035))&(r21>0)
    outside&=(out[:,:,0]<f[rows,slot,0,None])&(out[:,:,1]<f[rows,slot,1,None])
    for j in (0,1):
        a=np.flatnonzero(jj[:,j]>=0);outside[a,jj[a,j]]=False
    best=np.where(outside,score,-np.inf).argmax(1)
    cand=np.where(outside.any(1),k[best],cc)
    return dict(ix=ix,wk=wk,valide=ok.sum(1),f=f,null=bench,tr=tr,beta=beta,mix=both,w32=pair(old10),
            cand=cand,slot=slot,stima_alt=np.where(cand<cc,mix[rows,best],np.nan))
def task(g):
    rows=[]
    for m in aree:
        L,ap=bank[m]
        with np.load(old/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
        end=z['mo'][-1]
        a=build(z,L,ap,end)
        with np.load(old/f'pred_{g}_{m}.npz') as ar:
            np.testing.assert_array_equal(a['ix'],ar['ix'])
            np.testing.assert_allclose(a['w32'],ar['attese'][:,:,2],atol=2.e-11,rtol=0,equal_nan=True)
        cut=z['mo'][40 if g.endswith('A') else 62]
        zz={k:x.copy() for k,x in z.items()}
        for k in zz:
            if k.startswith('BP_'):zz[k][cut:]=0
        # Chiusure fino a cut-2, aperture fino a cut-1. Seconda formula dei momenti e del sistema.
        part=build(zz,L[:cut+63],ap[:cut],cut,True)
        for k,b in part.items():np.testing.assert_allclose(b,a[k][:len(b)],atol=3.e-10,rtol=0,equal_nan=True,err_msg=k)
        for j,label in enumerate(labels):
            tr=a['tr'][a['tr'][:,1]==j]
            rows.append([g,m,label,len(tr),sum(tr[:,4]>=13),int(min(tr[:,0]-tr[:,3])),int(tr[0,0]),len(a['ix']),cut])
        np.savez_compressed(q/f'stime_{g}_{m}.npz',**a)
        print(g,m,flush=True)
    return rows
if __name__=='__main__':
    bank={m:prev.loadmarket(m) for m in aree}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        x=sum(pool.map(task,sys.argv[1:] or gruppi,chunksize=1),[])
    df=pd.DataFrame(x,columns='gruppo area modello stime selezioni distacco primo revisioni prefisso'.split())
    print(df.sum(numeric_only=True))
    if not sys.argv[1:]:save('fit',df)
