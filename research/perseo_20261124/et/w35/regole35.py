from insieme35 import *
cost=.003+2/4750
def fisso(src,a,end):
    ix=a['ix'];r=ix.searchsorted(np.arange(end),'right')-1
    assert (ix[r]<=np.arange(end)).all()
    f=a['f'];null=a['null']
    direct=f[:,:,:12:3];up=f[:,:,1:12:3];loss=f[:,:,2:12:3]
    grade=.5*(direct+up-loss)+cost
    values=grade-.25*(loss-null[:,:,2:12:3])
    U=np.median(values,2)
    D=np.median(loss,2)
    veto=(a['caduta']<=np.log(.97))&(f[:,:,12]>=.5)
    cand=a['cand'];val=a['value']
    book=src.copy()
    # I codici 0,1,2,3,4 indicano mantenere, dimezzare, uscire, sostituire, peso variabile.
    codes={}
    def plan(key,u=U,filter=True,can=True,cut='halfzero',scale=1,only=True,base='TEMPI'):
        z=list(src[base]);w=z[1].copy();id=z[0].copy();shift=z[7].copy()
        k=cost*scale
        eligible=np.isfinite(u)&(w[ix]>0)
        if filter:eligible&=~veto
        if key=='DOPO':eligible&=a['caduta']<=np.log(.97)
        if key=='CONSENSO':eligible&=(values< -k).sum(2)>=3
        act=eligible&(u< -k)
        if cut=='continuous' or cut=='grid':
            raw=np.clip(1+(u+k)/np.maximum(.005,D),0,1)
            if cut=='grid':raw=np.round(4*raw)/4
            fac=np.where(act,raw,1)
        elif cut=='zero':fac=np.where(act,0.,1.)
        elif cut=='half':fac=np.where(act,.5,1.)
        elif cut=='none':fac=np.ones_like(u)
        else:fac=np.where(act,np.where(u< -2*k,0,.5),1.)
        rot=np.zeros_like(act)
        if can:
            ok=(act if only else eligible)&(cand[:,None]>=0)&(val[:,None]>k+.002)&((val[:,None]-u)>2*k+.002)
            j=np.where(ok,u,np.inf).argmin(1)
            rows=np.flatnonzero(ok.any(1));rot[rows,j[rows]]=True
            fac[rot]=1
            ii,jj=np.nonzero(rot[r]&(w[:end]>0))
            id[ii,jj]=cand[r[ii]];shift[ii,jj]=0
            assert np.all(id[ii,0]!=id[ii,1])
        codes[key]=np.select([rot,fac==0,fac==.5,fac==1],[3,2,1,0],4).astype('u1')
        w[:end]*=fac[r];z[0]=id;z[1]=w;z[7]=shift
        book[key]=tuple(z)
    plan('QUATTRO');plan('GRADI',can=False);plan('META',can=False,cut='half');plan('CASSA',can=False,cut='zero')
    plan('SCAMBIO',cut='none');plan('LIBERA',only=False,cut='none')
    plan('CONTINUA',cut='continuous');plan('QUOTE',cut='grid')
    plan('DIRETTA',u=np.median(direct,2)+cost,can=False)
    plan('DUE_VERSI',u=np.median(up-loss,2)+cost,can=False)
    plan('NEUTRA',u=np.median(grade,2),can=False)
    plan('SENZA_VETO',filter=False);plan('DOPO');plan('CONSENSO');plan('COSTO_DOPPIO',scale=2)
    for j,h in enumerate(['02','05','10','21']):plan('H'+h,u=values[:,:,j],can=False)
    plan('BP_Q',base='BP');plan('BP_GRADI',base='BP',can=False)
    assert list(book)==controlli+nuove
    return book,dict(azioni=np.stack([codes[k] for k in nuove]),U=U,D=D,veto=veto)
def seleziona(book,v,mo,dates):
    idx=[nomi.index(k) for k in rosa]
    plans={k:tuple(x.copy() for x in book['TEMPI']) for k in selezione}
    choice=np.ones((len(mo)-1,2),int);last=np.full(len(mo)-1,-1,int)
    scores=np.full((len(mo)-1,2,len(rosa)),np.nan)
    def ranks(y):
        return (y[:,None,:]>y[:,:,None]).sum(2)+.5*(y[:,None,:]==y[:,:,None]).sum(2)
    for j,(start,end) in enumerate(zip(mo,mo[1:])):
        if j<25:continue
        stop=mo[j-1];first=mo[max(0,j-1-36)]
        assert start-stop>=18
        last[j]=stop
        u=metric(v[:,idx,first:stop+1],dates[first:stop+1])
        for i,k in enumerate(selezione):
            sc=ranks(u['CAGR']) if i else 2*ranks(u['Calmar'])+ranks(u['Sortino'])
            scores[j,i]=sc.sum(0)
            key=rosa[sc.sum(0).argmin()];choice[j,i]=nomi.index(key)
            for x,y in zip(plans[k],book[key]):x[start:end]=y[start:end]
    return plans,dict(choice=choice,last=last,scores=scores)
