from stima34 import *
sys.path.insert(0,str(root/'W33'))
import regole33 as r33,confronto as b33
from regole33 import metric,scene
controlli='BP TEMPI E50 ME_SINGOLA ST_MERCATO SCUDO V_ME A_MERCATO'.split()
nuove='DURATA PERDITA PERSISTE PROFONDA SENZA_R SENZA_T GIORNI PRODOTTO RELATIVA OSSERVATA CONFERMA META2 META10 ZERO2 ZERO5 ZERO10 QUARTO TRE_QUARTI RIPRESA ATTESA BP_DURATA E50_D ME_D ST_D E50_R ME_R STOP_D'.split()
selezione=['PESO','ORIZZONTE','CRESCITA']
nomi=controlli+nuove+selezione
rosa=['TEMPI','TRE_QUARTI','DURATA','QUARTO','ZERO5','META2','META10','ZERO2','ZERO10']
confronti=[(k,'BP') for k in nomi[1:]]+[(k,'TEMPI') for k in nomi[2:]]+[('DURATA',b) for b in ['PERSISTE','SCUDO','PRODOTTO','SENZA_R','SENZA_T','RELATIVA','ZERO5','ATTESA','RIPRESA','PERDITA','STOP_D']]+[('ORIZZONTE','CRESCITA'),('ORIZZONTE','PESO'),('PESO','DURATA'),('E50_D','E50'),('ME_D','ME_SINGOLA'),('ST_D','ST_MERCATO'),('E50_R','E50'),('ME_R','ME_SINGOLA')]
assert len(confronti)==len(set(confronti))
def finestra(flag,ids,active,n=5,rec=None,lag=0):
    # Il segnale decide all'apertura con i dati fino alla vigilia.
    # Si chiude alla scadenza, alla perdita di identità o all'eventuale recupero.
    mask=np.zeros_like(flag)
    for c in range(2):
        expire=0;entry=-1;was=False
        for t in range(len(flag)):
            if not active[t,c] or t==0 or ids[t,c]!=ids[t-1,c]:
                expire=0;entry=-1;was=False
            new=active[t,c] and flag[t,c]
            if new and not was and t>=expire:
                entry=t+lag;expire=entry+n
            if (t<=entry and lag and not new) or (entry<t<expire and rec is not None and rec[t,c]):
                expire=0
            mask[t,c]=(entry<=t<expire and active[t,c])
            was=new
    return mask
def fisso(z,d,fer,state,dist,end,a,b,r2):
    sub,_=r33.fisso(z,d,fer,state,dist,end,b);sub.update(b33.aggiunte(z,d,fer,state,dist,end,b))
    book={k:sub[k] for k in controlli}
    pl=book['TEMPI'];ids=pl[0][:end];active=fer>0
    ix=a['ix'];t=np.arange(end);h=ix.searchsorted(t,'right')-1
    assert (ix[h]<=t).all()
    hit,depth,reco,speed,ret,temp,pers,under,bounce=a['f'].transpose(2,0,1)
    times=speed>=4;bad=(pers>=.15)&(pers>temp)
    deep=bad&(depth>=.03);slow=deep&times
    main=slow&(bounce<=.01)
    close5=d['m5']<=np.log(.96)
    prod=hit*(1-reco)
    vals=np.where(active[ix],bounce,np.nan);history=np.flatnonzero(np.isfinite(vals).any(1))
    med=np.full(len(ix),np.nan)
    for j in range(len(ix)):
        past=history[history<j][-104:]
        if len(past)>=26:med[j]=np.nanmedian(vals[past])
    flags=dict(DURATA=main,PERDITA=hit>=.25,PERSISTE=bad,PROFONDA=deep,SENZA_R=slow,
        SENZA_T=deep&(bounce<=.01),GIORNI=deep&(under>=5)&(bounce<=.01),
        PRODOTTO=(prod>=.15)&(prod>hit*reco)&(depth>=.03)&times&(bounce<=.01),
        RELATIVA=slow&(bounce<=med[:,None]),OSSERVATA=slow&close5,CONFERMA=main&close5)
    masks={k:finestra(f[h],ids,active) for k,f in flags.items()}
    for n in (2,10):masks['META'+str(n)]=finestra(main[h],ids,active,n)
    masks['RIPRESA']=finestra(main[h],ids,active,rec=(r2>0)&(d['b5'][:,None]>.55))
    masks['ATTESA']=finestra(main[h],ids,active,lag=2)
    def plan(k,mask,frac=.5,origin='TEMPI'):
        src=list(book[origin]);w=src[1].copy()
        lim=(w[:-1] if origin=='BP' else fer)*np.where(mask,frac,1.)
        w[:-1]=np.minimum(w[:-1],lim)
        src[1]=w;book[k]=tuple(src)
    for k,f in masks.items():plan(k,f)
    for n in (2,5,10):plan('ZERO'+str(n),masks['DURATA' if n==5 else 'META'+str(n)],0.)
    for k,x in [('QUARTO',.25),('TRE_QUARTI',.75)]:plan(k,masks['DURATA'],x)
    for k,u in [('BP_DURATA','BP'),('E50_D','E50'),('ME_D','ME_SINGOLA'),('ST_D','ST_MERCATO')]:
        plan(k,masks['DURATA'],origin=u)
    hold=(slow&(bounce>.01))[h]
    for k,u in [('E50_R','E50'),('ME_R','ME_SINGOLA')]:
        src=list(book[u]);w=src[1].copy();w[:-1]=np.where(hold,fer,w[:-1]);src[1]=w;book[k]=tuple(src)
    src=list(pl);mm=src[6].copy();mm[:-1]*=1.-.15*masks['DURATA'];src[6]=mm;book['STOP_D']=tuple(src)
    assert set(book)==set(controlli+nuove)
    return book,dict(main=main,slow=slow,rel=flags['RELATIVA'],finestra=masks['DURATA'],mediana=med)
def seleziona(book,v,mo,dates):
    idx=[nomi.index(k) for k in rosa]
    plans={k:tuple(x.copy() for x in book['TEMPI']) for k in selezione}
    choice=np.ones((len(mo)-1,3),int);last=np.full(len(mo)-1,-1,int)
    scores=np.full((len(mo)-1,3,len(rosa)),np.nan)
    def ranks(y):
        return (y[:,None,:]>y[:,:,None]).sum(2)+.5*(y[:,None,:]==y[:,:,None]).sum(2)
    for j,(start,end) in enumerate(zip(mo,mo[1:])):
        if j<25:continue
        stop=mo[j-1];first=mo[max(0,j-1-36)]
        assert start-stop>=18
        last[j]=stop
        u=metric(v[:,idx,first:stop+1],dates[first:stop+1])
        for i,k in enumerate(selezione):
            n=5 if i==0 else len(idx)
            sc=ranks(u['CAGR'][:,:n]) if i==2 else 2*ranks(u['Calmar'][:,:n])+ranks(u['Sortino'][:,:n])
            scores[j,i,:n]=sc.sum(0)
            key=rosa[sc.sum(0).argmin()];choice[j,i]=nomi.index(key)
            for x,y in zip(plans[k],book[key]):x[start:end]=y[start:end]
    return plans,dict(choice=choice,last=last,scores=scores)
