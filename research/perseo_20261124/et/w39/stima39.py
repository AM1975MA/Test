"""Calibrazione annidata. La stima unica è il controllo per il beneficio di separare i due stati."""
from pathlib import Path
import numpy as np,pandas as pd,os,multiprocessing as mp,sys,traceback
P=Path(__file__).resolve().parent
Q=P/'privato'
# 0 = assente, 1 = detenuto, 2 = tutti. Uscita e due alternative. Zero nelle X extra per l'uscita.
def fit(X,ok,trainable,ix,mo,Y):
    n=len(ix);k=X.shape[-1]
    hist=np.full((n,3,5),np.nan);log=[]
    pred=np.full((n,2,3),np.nan);choices=np.full((len(mo)-1,3),-1,np.int8)
    penalty=np.array([10.,100.,1000.])[:,None,None]*np.eye(k)
    for month,(st,en) in enumerate(zip(mo,mo[1:])):
        last=ix.searchsorted(st-13,side='right')
        train=trainable[:last]&np.isfinite(Y[:last]).all(-1)
        tr,tt=np.where(train);ntr=train.any(1).sum()
        if ntr<26:continue
        dates=np.flatnonzero(np.isfinite(hist[:last,0,0]))[-52:]
        assert ix[tr[-1]]+8<=st-5
        if len(dates)>=13:
            assert np.isfinite(hist[dates]).all() and (ix[dates]+13<=st).all()
            choice=hist[dates].mean(0).argmin(1)
        else:choice=np.ones(3,int)
        choices[month]=choice
        log.append([st,ix[tr[-1]]+8,ntr,len(dates),len(tr)])
        v,t=np.where(ok&(ix[:,None]>=st)&(ix[:,None]<en))
        if not len(v):continue
        W=(1./train.sum(1)[tr])[:,None]
        assert abs(W.sum()-ntr)<1.e-6
        A=X[tr,tt].transpose(1,0,2);y=Y[tr,tt].T
        mx=(A*W).sum(1)/ntr;my=(y*W.T).sum(1)/ntr
        dev=np.sqrt(((A-mx[:,None,:])**2*W).sum(1)/ntr)
        dev[dev<1.e-10]=1.
        Z=(A-mx[:,None,:])/dev[:,None,:];test=(X[v,t]-mx)/dev
        cov=Z.transpose(0,2,1)@(W*Z);rhs=Z.transpose(0,2,1)@(W*(y-my[:,None])[:,:,None])
        beta=np.linalg.solve(cov[:,None]+penalty,np.broadcast_to(rhs[:,None],(3,3,k,1)))[...,0]
        out=np.zeros((len(v),3,5))
        out[:,:,:3]=np.einsum('nsk,slk->nsl',test,beta)+my[None,:,None]
        out[:,:,3]=my
        pred[v,t]=out[:,np.arange(3),choice]
        # Le perdite sono filtrate per maturità all'inizio di ogni mese.
        seen=trainable[v,t]&np.isfinite(Y[v,t]).all(1)
        if seen.any():
            d=v[seen];err=(out[seen]-Y[v[seen],t[seen],:,None])**2
            start=np.r_[0,np.flatnonzero(np.diff(d))+1]
            hist[d[start]]=np.add.reduceat(err,start,axis=0)/np.diff(np.r_[start,len(d)])[:,None,None]
    return pred,choices,np.array(log).reshape(-1,5)
def run(f):
    with np.load(f) as a:
        x,z,ix,mo=map(a.__getitem__,['X','Z','ix','mo'])
        pesi,use,held,y=map(a.__getitem__,['pesi','use','held','y'])
    cut=mo[48];n=sum(ix<cut)
    X=np.zeros((len(ix),2,3,18));X[:,:,:,:11]=x[:,:,None,:];X[:,:,1:,11:]=z[:,None,:,:]
    assert np.isfinite(X).all()
    g,m=f.stem.split('_')[1:]
    log=[];choice=[];fore=[]
    # Duplicati esatti della popolazione e degli esiti possono condividere il risultato.
    cache={}
    for j in range(8):
        ok=(pesi[j]>0)&use
        X[...,0]=pesi[j,:,:,None];p=[];s=[]
        for state in range(3):
            use0=ok if state==2 else (ok&(held[j]==state))
            key=(pesi[j].tobytes(),use0.tobytes(),y[j][use0].tobytes())
            if key not in cache:
                r,b,l=fit(X,ok,use0,ix,mo,y[j]);part=y[j,:n].copy();part[ix[:n]+8>=cut]=np.nan
                r2,b2,l2=fit(X[:n],ok[:n],use0[:n],ix[:n],mo[:49],part)
                np.testing.assert_equal(r2,r[:n]);np.testing.assert_equal(b2,b[:48]);np.testing.assert_equal(l2,l[l[:,0]<cut])
                cache[key]=(r,b,l)
            r,b,l=cache[key];p.append(r);s.append(b)
            log.extend([[j,state,*line] for line in l])
        fore.append(p);choice.append(s)
    log=np.asarray(log)
    np.savez_compressed(Q/f'pred_{g}_{m}.npz',fore=fore,scelte=choice,log=log,ix=ix,mo=mo)
    row=[g,m,len(log),(log[:,2]-log[:,3]).min(),log[:,4].min(),log[:,5].max(),len(cache),n]
    print(*row,flush=True);return row
def job(f):
    try:return run(f)
    except Exception:traceback.print_exc();raise
if __name__=='__main__':
    files=sorted(Q.glob('dati_*.npz'))
    if sys.argv[1:]:files=[f for f in files if f.stem.split('_')[1] in sys.argv[1:]]
    else:assert len(files)==93
    with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
        out=pool.map(job,files,chunksize=1)
    if not sys.argv[1:]:pd.DataFrame(out,columns='gruppo area rifit distacco_min date_min validazione_max modelli prefisso'.split()).to_csv(P/'stima.csv',index=False)
