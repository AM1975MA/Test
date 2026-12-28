"""W35. Le funzioni decisionali non ricevono gli esiti delle previsioni correnti."""
import sys, os, numpy as np,pandas as pd,multiprocessing as mp
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'W32'))
import previsioni as prev
from previsioni import aree,gruppi
sys.path.insert(0,str(root/'W10'))
import conto
from previsioni import H
p=root/'W35';q=p/'privato'
cost=.003+2/4750
labels=[kind+str(h) for h in H for kind in ['netto','rialzo','perdita']]+['recupero']
def save(tag,df):df.to_csv(p/(tag+'.csv'),index=False,float_format='%.11g')
def netto(gross):return gross-(2/4750+.0015*(2+gross))
def ridge(months,ix,week,X,valid,resolve,h,independent=False,conditional=False):
    # La validazione confronta le vere stime dei mesi passati, incluse le settimane di avvio.
    n=X.shape[2];out=np.full(valid.shape,np.nan);meanout=out.copy()
    trace=[];pred={};history=[];errors=[];coefs=[];wk=np.flatnonzero(week[ix]);j=0
    for start,finish in zip(months[:-1],months[1:]):
        while j<len(wk) and ix[wk[j]]+h+5<=start:
            r=wk[j];t=ix[r];j+=1
            y=resolve(t)
            good=valid[r]&np.isfinite(y)
            if good.sum()<(1 if conditional else min(10,len(y))):continue
            u=X[r,good];y=y[good]
            uu=np.column_stack([u,y]);mean=uu.mean(0)
            history.append((mean,((u-mean[:n]).T@(uu-mean) if independent else u.T@uu)/len(u)))
            if r in pred:errors.append(((pred.pop(r)[good]-y[:,None])**2).mean(0))
        if len(history)<26:continue
        mu=np.mean([xx[0] for xx in history],0)
        if independent:
            cov=np.mean([g+np.outer(c[:n]-mu[:n],c-mu) for c,g in history],0)
            solve=lambda A,b:np.linalg.lstsq(A,b,rcond=None)[0]
        else:
            cov=np.mean([xx[1] for xx in history],0)-np.outer(mu[:n],mu)
            solve=np.linalg.solve
        co=np.array([solve(cov[:,:n]+np.eye(n)*k,cov[:,-1]) for k in (.1,1.,10.)]+[np.zeros(n)])
        score=np.mean(errors[-52:],0) if errors else np.full(4,np.nan)
        sel=int(score.argmin()) if len(errors)>=13 else 1
        trace.append([start,len(history),ix[wk[j-1]]+h,min(52,len(errors)),sel,*score])
        coefs.append(np.r_[mu,co.flatten()])
        for r in np.flatnonzero((ix>=start)&(ix<finish)):
            f=(X[r]-mu[:n])@co.T+mu[n]
            if conditional:f=np.clip(f,0,1)
            if week[ix[r]]:pred[r]=f
            out[r,valid[r]]=f[valid[r],sel];meanout[r,valid[r]]=mu[n]
    return out,meanout,np.array(trace),np.array(coefs)
def build(z,L,ap,pc,med,end,alt=False):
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
    xx=np.concatenate([core,np.stack([r2/.02,down/.015,peak/.06,bcast((broad(r5)-.5)*3)],2).clip(-4,4)],2)
    ok&=np.isfinite(xx).all(2)
    # Nuove caratteristiche note alla vigilia. Distinguere cali diffusi da debolezza relativa.
    weak=r5<=np.log(.97)
    ext=np.stack([weak.astype(float),np.maximum(0,-r5/.03-1),(r5-bcast(np.nanmedian(r5,1)))/.03,
                  (r21-bcast(np.nanmedian(r21,1)))/.06,down/np.maximum(vol,.001)],2).clip(-4,4)
    X=np.concatenate([xx,ext],2)
    ok&=np.isfinite(X).all(2)
    X=np.where(ok[:,:,None],X,0)
    del xx,core,ext
    R=np.arange(len(ix))[:,None]
    def pair(a):return np.where(jj>=0,a[R,jj.clip(min=0)],np.nan)
    data=dict(ix=ix,valid=ok.sum(1),caduta=pair(r5))
    pred=[];bench=[];v=[]
    def fit(aa,h,fn,cond=False):
        a,b,tr,beta=ridge(mo,ix,wk,X,ok&weak if cond else ok,fn,h,alt,cond)
        if aa%3 and not cond:a=np.maximum(0,a)
        assert np.min(tr[:,0]-tr[:,2])>=5
        pred.append(pair(a));bench.append(pair(b))
        data[f'tr{aa}']=tr;data[f'beta{aa}']=beta
        return a,b
    for i,h in enumerate(H):
        def net(t):
            r=ap[t+h,k]/ap[t,k]-1
            return netto(r) if not alt else (ap[t+h,k]*(1-.0015)-ap[t,k]*(1+.0015))/ap[t,k]-2/4750
        direct,_=fit(3*i,h,net)
        up,_=fit(3*i+1,h,lambda t:np.maximum(net(t),0))
        down,db=fit(3*i+2,h,lambda t:np.maximum(-net(t),0))
        v.append(cost+.5*(direct+up-down)-.25*(down-db))
    def rescue(t):
        # t-6 era la chiusura di riferimento per il segnale di t-1.
        path=L[t+64:t+69,k]
        target=L[t+58,k]
        return np.where(np.isfinite(path).all(0),np.max(path,0)>=target,np.nan)
    fit(12,5,rescue,True)
    data.update(f=np.stack(pred,2),null=np.stack(bench,2))
    utility=np.median(np.stack(v,2),2)
    price=pc[ix[:,None],k]
    liquid=(price>0)&(price<=4750)&(med[ix[:,None],k]*price>=47500)
    free=(k!=ids[ix,0,None])&(k!=ids[ix,1,None])
    good=liquid&free&np.isfinite(utility)
    vu=np.where(good,utility,-np.inf)
    who=vu.argmax(1);best=vu.max(1);has=np.isfinite(best)
    if alt:
        # Differenze infinitesime fra decomposizioni non devono cambiare il controllo sui massimi.
        assert (np.isclose(vu[np.arange(len(ix)),who],best)).all()
    data.update(cand=np.where(has,k[who],-1),value=np.where(has,best,np.nan),eligible=good.sum(1))
    return data
def task(g):
    rows=[]
    for m in aree:
        L,ap,pc,med=bank[m]
        with np.load(prev.q/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
        end=z['mo'][-1]
        a=build(z,L,ap,pc,med,end)
        cut=z['mo'][42 if g.endswith('A') else 60]
        zz={k:x.copy() for k,x in z.items()}
        for k in zz:
            if k.startswith('BP_'):zz[k][cut:]=0
        b=build(zz,L[:cut+63],ap[:cut],pc[:cut],med[:cut],cut,True)
        for k,arr in b.items():
            np.testing.assert_allclose(arr,a[k][:len(arr)],atol=5.e-10,rtol=0,equal_nan=True,err_msg=k)
        for j,label in enumerate(labels):
            tr=a['tr'+str(j)]
            assert (tr[tr[:,3]<13,4]==1).all()
            assert (tr[tr[:,3]>=13,4]==tr[tr[:,3]>=13,5:].argmin(1)).all()
            rows.append([g,m,label,len(tr),sum(tr[:,3]>=13),int(min(tr[:,0]-tr[:,2])),int(tr[0,0]),len(a['ix']),cut])
        np.savez_compressed(q/f'stime_{g}_{m}.npz',**a)
        print(g,m,flush=True)
    return rows
if __name__=='__main__':
    bank={}
    for m in aree:
        _,_,pc,_,_,med,_=conto.griglia(m,m=='TR')
        bank[m]=(*prev.loadmarket(m),pc,med)
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',4))) as pool:
        x=sum(pool.map(task,sys.argv[1:] or gruppi,chunksize=1),[])
    df=pd.DataFrame(x,columns='gruppo area modello stime selezioni distacco primo revisioni prefisso'.split())
    print(df.sum(numeric_only=True))
    if not sys.argv[1:]:save('fit',df)
