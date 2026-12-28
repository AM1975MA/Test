"""Previsioni a più orizzonti. L'esito a t+h è letto solo quando t+h+5 <= inizio mese."""
import numpy as np,pandas as pd,os,sys,multiprocessing as mp,warnings
from pathlib import Path
warnings.filterwarnings('ignore',category=RuntimeWarning)
root=Path(__file__).resolve().parents[1]
p=root/'W32';q=p/'privato';old=root/'W31/privato'
aree=['TR','USA','EU'];gruppi=['FULL']+['%02d%s'%(i,g) for i in range(1,16) for g in 'AB']
H=[2,5,10,21]
def loadmarket(m):
    with np.load(q/f'seg_FULL_{m}.npz') as u:days=pd.DatetimeIndex(u['dates'])
    with np.load(root/f'D2/inputs/Perseo_F29/frozen/corrette/{m}.npz') as u:
        c=pd.DatetimeIndex(u['dates']);o=c.get_loc(days[0]);assert o>=64 and c[o:o+len(days)].equals(days)
        return np.log(u['close'][o-64:o+len(days)]),u['open'][o:o+len(days)]
def ridge(months,ix,week,X,valid,resolve,h,independent=False):
    # La validazione confronta le vere stime dei mesi passati, incluse le settimane di avvio.
    n=X.shape[2];out=np.full(valid.shape,np.nan);meanout=out.copy()
    trace=[];pred={};history=[];errors=[];coefs=[];wk=np.flatnonzero(week[ix]);j=0
    for start,finish in zip(months[:-1],months[1:]):
        while j<len(wk) and ix[wk[j]]+h+5<=start:
            r=wk[j];t=ix[r];j+=1
            y=resolve(t)
            good=valid[r]&np.isfinite(y)
            if good.sum()<min(10,len(y)):continue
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
            if week[ix[r]]:pred[r]=f
            out[r,valid[r]]=f[valid[r],sel];meanout[r,valid[r]]=mu[n]
    return out,meanout,np.array(trace),np.array(coefs)
def signals(z,nav,L,ap,end,independent=False):
    # L contiene 64 chiusure anteriori al primo giorno. Le quotazioni di ogni t terminano a t-1.
    dates=pd.DatetimeIndex(z['dates'][:end]);mo=z['mo'][z['mo']<=end]
    assert mo[-1]==end
    ids=z['BP_ids'][:end];wt=z['BP_w'][:end];keep=z['keep'];cc=len(keep);k=np.flatnonzero(keep)
    wk=np.r_[True,np.diff(dates.isocalendar().week.to_numpy(int))!=0]
    ix=np.flatnonzero(wk|np.r_[True,(ids[1:]!=ids[:-1]).any(1)])
    loc=np.full(cc+2,-1);loc[k]=np.arange(len(k));jj=loc[ids[ix]]
    def hist(t):return L[(t+63)[:,None],k]
    def prev(d):return L[(ix+63-d)[:,None],k]
    c=prev(0);a,b,d=[c-prev(j) for j in [5,21,63]]
    hist21=np.diff(L[(ix+63)[:,None,None]-np.arange(21,-1,-1)[None,:,None],k[None,None,:]],axis=1)
    sig=np.nanstd(hist21,axis=1,ddof=1);down=np.sqrt(np.nanmean(np.minimum(hist21,0)**2,axis=1))
    seen=np.isfinite(hist21).sum(1)>=14;del hist21
    def breadth(r):return np.nanmean(np.where(np.isfinite(r),r>0,np.nan),axis=1)
    broad=breadth(b);med=np.nanmedian(b,axis=1)
    X=np.stack([a/.03,b/.06,d/.12,sig/.02,np.broadcast_to((broad[:,None]-.5)*3,b.shape),np.broadcast_to(med[:,None]/.06,b.shape)],axis=-1)
    X=np.clip(X,-4,4);ok=np.isfinite(X).all(2)&seen
    X=np.where(ok[:,:,None],X,0.)
    data=dict(ix=ix,week=wk,valid=ok.sum(1))
    R=np.arange(len(ix))[:,None]
    def pair(v):return np.where(jj>=0,v[R,jj],np.nan)
    key=[];coverage=[];bench=[];quality=[];exp=[]
    for h in H:
        def resolve(t):return np.log(ap[t+h,k]/ap[t,k])
        pred,mean,tr,co=ridge(mo,ix,wk,X,ok,resolve,h,independent)
        assert np.min(tr[:,0]-tr[:,2])>=5
        data[f'fit{h}']=tr;data[f'beta{h}']=co
        key.append(pair(pred));bench.append(pair(mean))
        cov=np.isfinite(pred)
        coverage.append(np.where(cov.any(1),(pred>np.log(1.0035)).sum(1)/np.maximum(cov.sum(1),1),np.nan))
        ixm=np.searchsorted(tr[:,0],ix,side='right')-1
        mse=tr[ixm,5:];best=tr[ixm,4].astype(int)
        quality.append(np.where((ixm>=0)&(tr[ixm,3]>=13),1-mse[np.arange(len(ix)),best]/np.maximum(mse[:,3],1.e-12),np.nan))
        exp.append(pred)
    # Miglior alternativa fra i titoli effettivamente osservabili alla vigilia.
    # Per evitare di premiare il rumore delle stime brevi, mediana su quattro rendimenti totali.
    allp=np.stack(exp,axis=2);joint=np.median(allp,axis=2)
    eligible=(b>0)&(joint>np.log(1.0035))&(np.sum(allp>0,axis=2)>=3)
    eligible[R,jj.clip(min=0)]&=(jj<0)
    # Escludere anche il primo strumento se uno dei due posti è vuoto e l'altro è il primo.
    for j in (0,1):eligible[np.flatnonzero(jj[:,j]>=0),jj[jj[:,j]>=0,j]]=False
    rank=np.where(eligible,joint,-np.inf)
    best=rank.argmax(1);alternate=np.where(eligible.any(1),k[best],cc)
    alt_score=np.where(alternate<cc,rank.max(1),np.nan)
    expected=np.stack(key,axis=2);pair_score=np.median(expected,axis=2)
    weakest=np.where((wt[ix]>0)&np.isfinite(pair_score),pair_score,np.inf).argmin(1)
    chosen=ids[ix][np.arange(len(ix)),weakest]
    trials=(alternate<cc)&(chosen<cc)&(wt[ix].sum(1)>0)&wk[ix]&np.isfinite(pair_score).all(1)
    prob=np.full(len(ix),.5);nprob=np.zeros(len(ix),int);pending=[];wins=[]
    for j,t in enumerate(ix):
        while pending and pending[0][0]+10<=t:
            u,x,y=pending.pop(0)
            rx=ap[u+5,x]/ap[u,x]-1;ry=ap[u+5,y]/ap[u,y]-1
            if np.isfinite(rx+ry):wins.append(int(rx>.0035 and rx>ry+.0035))
        nprob[j]=min(52,len(wins));prob[j]=(4+sum(wins[-52:]))/(8+nprob[j])
        if trials[j]:pending.append((t,alternate[j],chosen[j]))
    data.update(attese=expected,media=np.stack(bench,axis=2),quota=np.stack(coverage,1),skill=np.stack(quality,1),
            candidato=alternate,score_alt=alt_score,debole=weakest,prob=prob,nprob=nprob,prove=trials,
            vol=pair(sig)*np.sqrt(252),semi=pair(down)*np.sqrt(252),m5=pair(a),m21=pair(b))
    # Lettura giornaliera di partecipazione e recupero.
    ti=np.arange(end);now=ti+63
    broad5=breadth(hist(ti)-hist(ti-5))
    ii=np.minimum(ids,cc-1)
    def pc(n):
        dif=L[now[:,None],ii]-L[now[:,None]-n,ii]
        return np.nansum(dif*wt,1)/np.maximum(wt.sum(1),1.e-10)
    r2=pc(2);r5=pc(5)
    data.update(b5=broad5,r2=r2,r5=r5)
    # I modelli del conto non leggono mai il saldo dell'apertura di decisione.
    step=np.flatnonzero(wk)
    prevv=np.r_[10000.,nav[:end-1]];dd=1.-prevv/np.maximum.accumulate(prevv)
    def loss(h):return prevv/prevv[np.maximum(0,ti-h)]-1.
    vol=pd.Series(np.diff(np.log(prevv),prepend=np.log(10000.))).rolling(21,min_periods=3).std().fillna(0).to_numpy()
    feat=np.stack([dd/.1,loss(5)/.04,loss(21)/.1,vol/.02,(broad5-.5)*3,r2/.02,r5/.04],axis=1)
    f=np.clip(np.nan_to_num(feat[step]),-4,4)[:,None,:]
    for h,name in [(2,'ripresa'),(10,'rischio')]:
        def esito(t):
            return np.array([float(nav[t+h]>nav[t] if h==2 else nav[t+1:t+11].min()<=nav[t]*.96)])
        e,mm,tr,co=ridge(mo,step,wk,f,np.ones((len(step),1),bool),esito,h,independent)
        data[name]=np.clip(e[:,0],0,1);data['ref_'+name]=mm[:,0]
        data['fit_'+name]=tr;data['beta_'+name]=co
        assert np.min(tr[:,0]-tr[:,2])>=5
    return data
def task(g):
    rows=[]
    for m in aree:
        with np.load(q/f'seg_{g}_{m}.npz') as ar:z=dict(ar)
        with np.load(old/f'test_{g}_{m}.npz') as a:nav=a['intero'][0,0]
        end=z['mo'][-1];l,ap=bank[m]
        d=signals(z,nav,l,ap,end)
        # Cinque sedute deve replicare il ramo W31B.
        with np.load(old/f'b_{g}_{m}.npz') as b:
            oldpred=b['pre5'][d['ix']]
            np.testing.assert_allclose(d['attese'][:,:,1],oldpred,rtol=0,atol=2.e-11,equal_nan=True)
            np.testing.assert_array_equal(d['fit5'][:,:5],b['fit5'])
        cut=z['mo'][39 if g.endswith('A') else 59]
        zz={k:x.copy() for k,x in z.items()}
        for k in zz:
            if k.startswith('BP_'):zz[k][cut:]=0
        # Seconda formula dei momenti centrati e delle regressioni su tutti i mesi.
        alt=signals(z,nav,l,ap,end,True)
        for k in d:np.testing.assert_allclose(alt[k],d[k],atol=2.e-10,rtol=0,equal_nan=True,err_msg=k)
        prefix=signals(zz,nav[:cut],l[:cut+64],ap[:cut],cut)
        for k,x in prefix.items():np.testing.assert_allclose(x,d[k][:len(x)],atol=1.e-12,rtol=0,equal_nan=True,err_msg=k)
        np.savez_compressed(q/f'pred_{g}_{m}.npz',**d)
        for tag in ['2','5','10','21','_ripresa','_rischio']:
            tr=d['fit'+tag]
            rows.append([g,m,tag,len(tr),sum(tr[:,3]>=13),int(np.min(tr[:,0]-tr[:,2])),len(d['ix']),cut])
        print(g,m,flush=True)
    return rows
if __name__=='__main__':
    bank={m:loadmarket(m) for m in aree}
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',5))) as pool:
        x=sum(pool.map(task,gruppi if not sys.argv[1:] else sys.argv[1:],chunksize=1),[])
    a=pd.DataFrame(x,columns='gruppo area modello stime selezioni distacco revisioni taglio'.split())
    print(a.sum(numeric_only=True))
    if not sys.argv[1:]:a.to_csv(p/'fit.csv',index=False)
