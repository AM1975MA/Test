from stima import *
controlli='BP TEMPI MERCATO ME_SINGOLA ST_MERCATO SINGOLA E50 STOP_STRETTO'.split()
nuove='SCUDO STOP_R PESO PROB AMPIEZZA SENZA_R PIENO SEVERA COPERTA CASSA CAMBIA CASSA_ALT CASSA_MISTA BP_SCUDO ST_PESO ME_PESO RELATIVA REL_PESO'.split()
selezione='EQUILIBRIO CRESCITA'.split()
nomi=controlli+nuove+selezione
rosa='BP TEMPI MERCATO ME_SINGOLA ST_MERCATO E50 SCUDO STOP_R PESO CASSA'.split()
scene=['vigilia','ritardo','vol10','cap_rit','vol1','base22','base24']
confronti=[(k,'BP') for k in nomi[1:]]+[(k,'TEMPI') for k in nomi[2:]]+[('SCUDO',b) for b in ['PESO','STOP_R','SENZA_R','PROB','ME_SINGOLA','ST_MERCATO']]+[('ST_PESO','ST_MERCATO'),('ME_PESO','ME_SINGOLA'),('CAMBIA','CASSA_ALT'),('CASSA_MISTA','CASSA'),('EQUILIBRIO','CRESCITA'),('RELATIVA','REL_PESO')]
assert len(confronti)==len(set(confronti))
def metric(v,d):
    y=(d[-1]-d[0]).days/365.2425
    rr=v[...,1:]/v[...,:-1]-1;dd=100*(v/np.maximum.accumulate(v,-1)-1.)
    cagr=100*((v[...,-1]/v[...,0])**(1/y)-1);loss=dd.min(-1)
    ds=np.minimum(0.,rr);risk=np.sqrt((ds*ds).mean(-1))
    return dict(CAGR=cagr,maxDD=loss,Calmar=cagr/np.maximum(1.e-10,-loss),Sortino=rr.mean(-1)*np.sqrt(252)/np.maximum(1.e-10,risk))
def fisso(z,d,fer,state,dist,end,a):
    import regole32 as R,supplemento as B
    book,aux=R.proposte(z,d,fer,state,dist,end)
    book.update(B.ricette(z,d,fer,state,dist,end)[0])
    out={k:book[k] for k in controlli}
    ix=a['ix'];t=np.arange(end);h=ix.searchsorted(t,'right')-1
    assert (ix[h]<=t).all()
    pr,dd,rec,speed,_=a['f'].transpose(2,0,1)
    mix=a['mix'];th=np.log(1.0035)
    valid=np.isfinite(mix)&np.isfinite(rec)&np.isfinite(speed)
    hi=pr>=.25;big=dd>=.04;slow=(rec<.50)&(speed>=4)
    danger=hi&big&slow&valid
    rel=np.zeros_like(danger)
    cal=np.where(valid[:,:,None]&(fer[ix,:,None]>0),a['f'][:,:,:2],np.nan)
    sample=np.flatnonzero(np.isfinite(cal[:,:,0]).any(1))
    for j in range(len(ix)):
        past=sample[sample<j][-104:]
        if len(past)<26:continue
        val=np.nanquantile(cal[past].reshape(-1,2),.80,axis=0)
        rel[j]=((a['f'][j,:,:2]>=val).all(1)&slow[j]&valid[j])
    def test(name,flag,held=True,stop=True,parent='TEMPI',weak=None,full=False):
        if weak is None:weak=mix<th
        u=flag&valid
        fac=np.where(u&weak,np.where(mix<0,.50,.75),1.) if held else np.ones_like(mix)
        if full:fac=np.where(u,.5,1.)
        if name=='CASSA':fac=np.where(u&weak,0.,1.)
        plan=list(book[parent])
        w=plan[1].copy();w[:-1]=np.minimum(w[:-1],fac[h]*(w[:-1] if parent=='BP' else fer))
        plan[1]=w
        if stop:
            mm=plan[6].copy();mm[:-1]*=1.-.15*u[h];plan[6]=mm
        out[name]=tuple(plan)
    test('SCUDO',danger);test('STOP_R',danger,False);test('PESO',danger,stop=False)
    test('PROB',hi);test('AMPIEZZA',big);test('SENZA_R',hi&big)
    test('PIENO',danger,full=True);test('SEVERA',danger&(mix<0))
    test('COPERTA',danger&(mix<.1*dd),weak=mix<.1*dd)
    test('CASSA',danger,stop=False);test('BP_SCUDO',danger,parent='BP')
    test('ST_PESO',danger,stop=False,parent='ST_MERCATO')
    test('ME_PESO',danger,stop=False,parent='ME_SINGOLA')
    test('RELATIVA',rel);test('REL_PESO',rel,stop=False)
    idx,w,mode,br,cp,sh,mm,shift=book['TEMPI'];cc=len(z['keep']);slot=a['slot'][h];cand=a['cand'][h]
    mask=(cand<cc)&(fer[t,slot]>0)&(danger&(mix<th))[h,slot]
    r=t[mask];s=slot[mask]
    ids=idx.copy();ids[r,s]=cand[mask];delta=shift.copy();delta[r,s]=0
    assert (ids[r,0]!=ids[r,1]).all() and (ids[r,s]!=idx[r,s]).all() and z['keep'][ids[r,s]].all()
    left=w.copy();left[r,s]=0.
    mixed=out['CASSA'][1].copy();mixed[r,s]=w[r,s]
    out['CAMBIA']=ids,w,mode,br,cp,sh,mm,delta
    out['CASSA_ALT']=idx,left,mode,br,cp,sh,mm,shift
    out['CASSA_MISTA']=ids,mixed,mode,br,cp,sh,mm,delta
    assert set(out)==set(controlli+nuove)
    return out,dict(danger=danger,rel=rel,mask=mask)
def seleziona(book,v,mo,dates):
    # v ha forma [scenario, regola, giorno]. Solo passato già maturato.
    idx=[nomi.index(k) for k in rosa];n=mo[-1]+1
    plans={k:tuple(x.copy() for x in book['BP']) for k in selezione}
    choice=np.zeros((len(mo)-1,2),int);last=np.full(len(mo)-1,-1,int)
    scores=np.full((len(mo)-1,2,len(rosa)),np.nan)
    def ranks(y):
        return (y[:,None,:]>y[:,:,None]).sum(2)+.5*(y[:,None,:]==y[:,:,None]).sum(2)
    for j,(start,end) in enumerate(zip(mo,mo[1:])):
        if j<25:continue
        stop=mo[j-1];first=mo[max(0,j-1-36)]
        assert start-stop>=18
        last[j]=stop
        u=metric(v[:,idx,first:stop+1],dates[first:stop+1])
        scores[j,0]=(2*ranks(u['Calmar'])+ranks(u['Sortino'])).sum(0)
        scores[j,1]=ranks(u['CAGR']).sum(0)
        for i,k in enumerate(selezione):
            key=rosa[scores[j,i].argmin()];choice[j,i]=nomi.index(key)
            for x,y in zip(plans[k],book[key]):x[start:end]=y[start:end]
    return plans,dict(choice=choice,last=last,scores=scores)
