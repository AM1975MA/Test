"""W31. Ogni data t vede al più la chiusura t-1 e le stime del mese corrente."""
import numpy as np,pandas as pd
import warnings
warnings.filterwarnings('ignore',category=RuntimeWarning)
nomi='BP FERMO DIRETTA COPPIA SEPARA TEMPI STOP GRADI2 REGOLA SENZA_PESI SENZA_TEMPI SENZA_GRADI CASSA ZERO META BLOCCO DUE PROFONDA AMPIEZZA CASSA_BP CASSA_DIRETTA MOMENTO SINGOLO NOVANTA'.split()
padri={k:('BP' if k=='CASSA_BP' else 'DIRETTA' if k=='CASSA_DIRETTA' else 'REGOLA') for k in nomi[12:]}
scenari='vigilia ritardo vol10 cap_rit vol1'.split()
def regressione(x,y,tx):
    mu=x.mean(0);sd=x.std(0)
    def norm(a):return np.clip((a-mu)/np.where(sd>1.e-9,sd,1.),-3,3)
    f=norm(x);r=f-f.mean(0);g=norm(tx)-f.mean(0)
    A=r.T@r/len(y);u=r.T@(y-y.mean())/len(y)
    beta=np.stack([np.linalg.solve(A+l*np.eye(A.shape[0]),u) for l in [.1,1.,10.]])
    return np.column_stack((g@beta.T,np.zeros(len(tx))))+y.mean()
def previsioni(mo,week,X,nav):
    """I bersagli si formano solo al cutoff mensile. Gli errori interni sono di mesi precedenti."""
    pred=np.full((len(week),4),np.nan);sel=np.full(len(week),np.nan);audit=[]
    for a,b in zip(mo[:-1],mo[1:]):
        it=np.flatnonzero(week+26<=a);te=np.flatnonzero((week>=a)&(week<b))
        if len(it)<52:continue
        assert week[it[-1]]+21<=a-5 and (week[te]>=a).all()
        y=np.log(nav[week[it]+21]/nav[week[it]])
        pred[te]=regressione(X[it],y,X[te])
        val=it[np.isfinite(pred[it,0])][-78:]
        j=1
        if len(val)>=26:
            err=pred[val]-y[val,None]
            j=np.mean(err**2,axis=0).argmin()
        sel[te]=pred[te,j]
        audit.append([a,len(it),week[it[-1]]+21,len(val),j])
    return sel,pred,np.array(audit,int).reshape(-1,5)
def calcola(z,market,base,nav,end):
    r,l,o=market
    day=pd.DatetimeIndex(z['dates']);mo=z['mo'];n=len(day);keep=z['keep'];cash=len(keep)
    ids,w,mode,br,cp,sh,_,_=base['BP'];fer=base['FERMO'][1]
    iso=day.isocalendar().week.to_numpy(int)
    wk=np.r_[True,iso[1:]!=iso[:-1]]
    settimana=np.flatnonzero(wk[:end])
    corte=mo[mo<=end];assert corte[-1]==end
    cambio=np.r_[True,(ids[1:]!=ids[:-1]).any(1)]
    idx=np.flatnonzero((wk|cambio)[:end]);t=np.arange(n)
    def ffill(ti,x):return x[np.searchsorted(ti,t,side='right')-1]
    ii=idx+o;jj=np.minimum(ids[idx],cash-1)
    def clamp(v):return np.where(ids[idx]<cash,v,np.nan)
    def lag(k):return clamp(l[ii[:,None]-1,jj]-l[ii[:,None]-1-k,jj])
    a,b,c=lag(5),lag(21),lag(63)
    tr=r[ii[:,None,None]-np.arange(21,0,-1)[None,:,None],jj[:,None,:]]
    tr=np.where((ids[idx]<cash)[:,None,:],tr,np.nan)
    sig=np.nanstd(tr,axis=1,ddof=1);ok=(np.isfinite(tr).sum(1)>=14)
    def broad(k,ti):
        x=l[o+ti-1][:,keep]-l[o+ti-1-k][:,keep]
        return np.nanmean(np.where(np.isfinite(x),x>0,np.nan),axis=1),np.nanmedian(x,axis=1)
    b5,med5=broad(5,np.arange(end));b21,med21=broad(21,idx)
    capit=(a<=-2*np.maximum(.001,sig)*np.sqrt(5))&(b5[idx,None]<.30)&ok
    inv=(b<0)&((c<0)|(b21[:,None]<.40))&ok
    pull=(a<0)&(b>0)&ok
    state=np.select([capit,inv,pull],[3,2,1],0)
    severity=np.clip(-b/(np.maximum(.001,sig)*np.sqrt(21)*2),0.,1.)
    loss=np.where(state==2,.10+.30*severity,np.where(state==3,.15,0.))
    st=ffill(idx,state);size=ffill(idx,loss)
    shift=np.select([st==2,(st==1)|(st==3)],[1,-1],0)
    mult=np.where(st==1,.85,1.)
    # Gli incrementi sono associati al titolo anche in caso di scambio delle colonne.
    def ieri(u):
        return np.vstack([np.zeros((1,2)),((ids[1:,:,None]==ids[:-1,None,:])*u[:-1,None,:]).sum(2)])
    inc=np.maximum(fer-ieri(fer),0.)
    h=np.arange(end)[:,None]+o-1;v=np.minimum(ids[:end],cash-1)
    weak=(l[h,v]<l[h-5,v])|(b5[:,None]<.40)
    no_rebound=~(l[h,v]>l[h-2,v])
    wait=np.zeros_like(w);wait[:end]=inc[:end]*weak*no_rebound/3
    # Tanto la quota rinviata oggi quanto quella di ieri sono cancellate se il pieno scende.
    aged=np.minimum(fer,np.maximum(0.,ieri(wait)-np.maximum(ieri(fer)-fer,0.)))
    grad=np.maximum(0.,fer-wait-aged)
    pair=(fer*size).sum(1)/np.maximum(1.e-10,fer.sum(1))
    def plan(weights,cap=cp,timing=False,tight=False):
        return (ids,weights,mode,br,cap,sh,mult if tight else np.ones_like(w),shift if timing else np.zeros_like(st))
    regular=grad*(1-size)
    book={k:base[k] for k in nomi[:3]}
    book.update(COPPIA=plan(fer,np.minimum(cp,1.-pair)),SEPARA=plan(fer*(1-size)),
        TEMPI=plan(fer,timing=True),STOP=plan(fer,timing=True,tight=True),GRADI2=plan(grad),
        REGOLA=plan(regular,timing=True),SENZA_PESI=plan(grad,timing=True),
        SENZA_TEMPI=plan(regular),SENZA_GRADI=plan(fer*(1-size),timing=True))
    def mean(x):
        good=np.isfinite(x);ww=good*w[idx]
        return (ww*np.nan_to_num(x)).sum(1)/np.maximum(ww.sum(1),1.e-12)
    sub=np.searchsorted(idx,settimana)
    # Previsione della strategia BP su tutte le settimane, anche se la variante è liquida.
    feats=np.column_stack([mean(a),mean(b),mean(c),mean(sig),b5[idx],b21,med5[idx],med21,
                          w[idx].sum(1)*cp[idx],mean(np.minimum(a,0.)**2)])[sub]
    x=np.nan_to_num(feats,nan=0.)
    pred,allp,audit=previsioni(corte,settimana,x,nav)
    weak21=(x[:,1]<0)&(x[:,5]<.40)
    neg=pred<=0;deep=(pred<np.log(.995))&weak21
    factor=ffill(settimana,np.select([deep,neg],[0.,.5],1.))
    def vet(plan,f):
        return (plan[0],plan[1]*f[:,None],*plan[2:])
    def flat(flag):return ffill(settimana,1.-flag.astype(float))
    block=regular.copy();stop=ffill(settimana,neg)
    for i in np.flatnonzero(stop[:end]):
        before=(block[i-1][None,:]*(ids[i,:,None]==ids[i-1,None,:])).sum(1) if i else np.zeros(2)
        block[i]=np.minimum(block[i],before)
    main=book['REGOLA']
    book.update(CASSA=vet(main,factor),ZERO=vet(main,flat(neg)),META=vet(main,1.-.5*stop),
        BLOCCO=plan(block,timing=True),DUE=vet(main,flat(neg&np.r_[False,neg[:-1]])),
        PROFONDA=vet(main,flat(deep)),AMPIEZZA=vet(main,flat(weak21)),CASSA_BP=vet(book['BP'],factor),
        CASSA_DIRETTA=vet(book['DIRETTA'],factor),MOMENTO=vet(main,flat((x[:,1]<0)&(x[:,2]<0))),
        SINGOLO=plan(regular*(1.-.5*ffill(idx,(b<0)&(c<0))),timing=True),
        NOVANTA=vet(main,np.full(n,.90)))
    assert list(book)==nomi
    return book,dict(weekly=settimana,X=x,pred=pred,allp=allp,fit=audit,st=st[:end],factor=factor[:end],
            stato_data=idx,livelli=state,amp=b21,interventi=(wait[:end]>1e-10))
