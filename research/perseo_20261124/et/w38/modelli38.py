"""Stime separate per base di portafoglio, politica e bersaglio. Un peso totale per data."""
from opportunita import *
parti={'A':range(4,7),'B':range(7,11),'T':range(11,15),'G':range(15,19)}
design=['','ABTG','BTG','ATG','ABG','ABT','A','B','T','G']
colonne=[list(range(4))+[j for h in letters for j in parti[h]] for letters in design]
def fit(X,ok,ix,mo,Y,nmodel):
    n=len(ix);nd=Y.shape[-1]
    # Maturazione separata dalla decisione, inclusi i bersagli a scadenza breve.
    hist=np.full((n,nmodel,5,nd),np.nan)
    pred=np.full((n,2,nmodel,nd),np.nan);log=[]
    picks=np.full((len(mo)-1,nmodel,nd),-1,np.int8)
    for month,(st,en) in enumerate(zip(mo,mo[1:])):
        last=ix.searchsorted(st-13,side='right')
        train=ok[:last]&np.isfinite(Y[:last]).all(-1)
        tr,tt=np.where(train);ntr=train.any(1).sum()
        if ntr<26:continue
        dates=np.flatnonzero(np.isfinite(hist[:last,0,0,0]))[-52:]
        assert ix[tr].max()+8<=st-5
        if len(dates)>=13:
            assert np.isfinite(hist[dates]).all() and (ix[dates]+13<=st).all()
            choice=hist[dates].mean(0).argmin(1)
        else:choice=np.ones((nmodel,nd),int)
        picks[month]=choice
        log.append([st,ix[tr[-1]]+8,ntr,len(dates),len(tr)])
        v,t=np.where(ok&(ix[:,None]>=st)&(ix[:,None]<en))
        if not len(v):continue
        W=(1./train.sum(1)[tr])[:,None]
        assert abs(W.sum()-ntr)<1.e-6
        Z=X[tr,tt];y=Y[tr,tt]
        mx=(Z*W).sum(0)/ntr;my=(y*W).sum(0)/ntr
        dev=np.sqrt(((Z-mx)**2*W).sum(0)/ntr)
        dev[dev<1.e-10]=1.
        Z=(Z-mx)/dev;test=(X[v,t]-mx)/dev
        cov=Z.T@(W*Z);rhs=Z.T@(W*(y-my))
        out=np.zeros((len(v),nmodel,5,nd));out[:,:,4,:3]=.5
        for model,kk in enumerate(colonne[:nmodel]):
            mat=cov[np.ix_(kk,kk)]+np.eye(len(kk))*np.array([10.,100.,1000.])[:,None,None]
            beta=np.linalg.solve(mat,np.broadcast_to(rhs[kk],(3,len(kk),nd)))
            out[:,model,:3]=(test[:,kk]@beta).transpose(1,0,2)+my
            out[:,model,3]=my
        out[...,:3]=out[...,:3].clip(0,1)
        pred[v,t]=np.take_along_axis(out,choice[None,:,None,:],axis=2)[:,:,0]
        # Le perdite di validazione sono archiviate, poi lette solo fino a last.
        seen=np.isfinite(Y[v,t]).all(1)
        for ii in np.unique(v[seen]):
            use=(v==ii)&seen
            hist[ii]=np.mean((out[use]-Y[v[use],t[use],None,None,:])**2,axis=0)
    return pred,picks,np.array(log)
def job(pair):
    g,m=pair
    with np.load(Q/f'X_{g}_{m}.npz') as ar:
        X=ar['X'];ok=ar['ok'];Y=ar['Y'];pesi=ar['pesi'];ix=ar['ix']
    with np.load(Q/f'valori_{g}_{m}.npz') as ar:
        y=ar['y'];mo=ar['mo'];np.testing.assert_equal(ix,ar['ix'])
    pv=[];lg=[];sc=[];cut=mo[48];n=sum(ix<cut)
    for h in range(3):
        X[...,0]=pesi[h];mask=ok&(pesi[h]>0)
        tar=np.concatenate((Y,y[h*4:h*4+4].transpose(1,2,0,3).reshape(len(ix),2,12)),2)
        assert np.isfinite(tar[mask&(ix[:,None]+8<=mo[-1]),3:]).all()
        models=10 if h==2 else 6
        pred,picks,log=fit(X,mask,ix,mo,tar,models)
        part=tar[:n].copy();part[ix[:n]+8>=cut]=np.nan
        p2,s2,l2=fit(X[:n],mask[:n],ix[:n],mo[:49],part,models)
        np.testing.assert_equal(p2,pred[:n]);np.testing.assert_equal(s2,picks[:48]);np.testing.assert_equal(l2,log[log[:,0]<cut])
        lg.extend([[h,*line] for line in log]);sc.append(picks[:,:6])
        pv.extend(pred[:,:,:6,3:].reshape(len(ix),2,6,4,3).transpose(3,2,0,1,4))
    np.savez_compressed(Q/f'prev_{g}_{m}.npz',prev=pv,prob=pred[:,:,:,:3],scelte=sc,extra=picks[:,6:],log=lg,ix=ix,mo=mo)
    lg=np.array(lg)
    row=[g,m,len(lg),(lg[:,1]-lg[:,2]).min(),lg[:,3].min(),lg[:,4].max(),n,np.isfinite(pred[...,0,0]).sum()]
    print(*row,flush=True);return row
if __name__=='__main__':
    data=[job((g,m)) for g in sys.argv[1:] for m in aree] if sys.argv[1:] else None
    if data is None:
        with mp.get_context('fork').Pool(int(os.getenv('JOBS',6))) as pool:
            data=pool.map(job,[(g,m) for g in gruppi for m in aree],chunksize=1)
        salva('verifica_stima',data,'gruppo area rifit distacco_min date_min validazione_max prefisso previsioni'.split())
