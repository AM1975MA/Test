"""Riscontro delle rotazioni mediante inventario di vigilia e movimenti simulati.
Non importa il simulatore né i modelli previsivi."""
import numpy as np
QUOTE=('ferme','quarto','meta','tre_quarti','intere')
AGGIUNTE=('eventi',)+QUOTE+('vincoli','vincoli_giorni','ridotte_volumi')
def apri(leggi,src):
    return leggi(src,'azioni'),leggi(src,'limiti')
def chiavi(azioni,limiti,attese):
    assert set(azioni.files)==set(limiti.files)==attese
def eventi(azioni,limiti,k):
    return azioni[k],limiti[k]
def modulate(eventi):
    if eventi is None:return np.empty((0,2))
    z=eventi[0]
    return z[z[:,9]<1][:,[0,9]]
def riscontro(p,ritardo,inizio,parte,ids,w,quote,cap,capitale,
              cassa,tm,jm,lotti,t,j,q,stop,urgente,allarme,u,z,tr,nuovo=None):
    assert z.ndim==2 and z.shape[1]==24 and tr.ndim==2 and tr.shape[1]==9
    assert np.isfinite(z[:,:16]).all() and np.isfinite(tr).all()
    assert np.array_equal(z[:,:4],z[:,:4].astype(int)) and np.array_equal(tr,tr.astype(int))
    h,k,a,b=z[:,:4].T.astype(int)
    fraz=z[:,9]
    n=len(p['days'])
    bm=int(p['bm'])
    assert np.isin(fraz,np.arange(5)/4).all() and (np.diff(k)>0).all()
    assert (h>=inizio).all() and (k<n-1).all() and (k==h+ritardo).all()
    assert np.all((a>=0)&(a<len(p['ix']))&(b>=0)&(b<len(p['ix'])))
    assert ((a!=b)&(a!=bm)&(b!=bm)).all()
    assert np.allclose(z[:,4],capitale[k],rtol=0.,atol=1.e-7)
    assert np.allclose(z[:,7],cassa[k],rtol=0.,atol=1.e-7)
    if nuovo is not None:
        ingressi=np.sort(j[nuovo]*n+t[nuovo])
        posto=np.searchsorted(ingressi,a*n+k)-1
        assert np.all(posto>=0) and np.array_equal(ingressi[posto]//n,a)
        prezzo=p['op'][ingressi[posto]%n,a]
        assert np.allclose(z[:,8],p['pc'][k,a]/prezzo-1,rtol=0.,atol=1.e-10)
    assert (z[:,5:7]>0).all()
    assert np.all(cap[h]>=1.-1.e-12)
    # Una riga per ciascuna componente attiva di ogni seduta modulata.
    data,asta,tit,iniz,ob,lim,prima,pieno,eff=tr.astype(int).T
    assert np.all((tit>=0)&(tit<len(p['ix'])))
    assert np.all((asta>=data)&(asta<data+5)&(asta<n-1)&(tit!=bm))
    assert np.all(tr[:,3:]>=0) and (np.diff(asta)>=0).all()
    assert np.array_equal(np.unique(data),k[fraz<1.])
    assert np.unique(asta).size==np.unique(np.c_[asta,data],axis=0).shape[0]
    giorni=np.unique(np.r_[k,asta])
    assert not np.isin(giorni,t[urgente]).any()
    assert (cap[giorni-ritardo]>=1.-1.e-12).all()
    indice=np.full(n,-1);indice[giorni]=np.arange(len(giorni))
    # I codici interi rappresentano una coppia (asta, strumento).
    nf=len(p['ix'])
    presenti=(indice[tm]>=0)&(jm!=bm)
    portafoglio=tm[presenti]*nf+jm[presenti]
    hh=giorni-ritardo
    ammessi=(ids[hh]!=bm)&(w[hh]>0)&(quote[hh,:1]>0)
    programma=(giorni[:,None]*nf+ids[hh])[ammessi]
    codici,inv=np.unique(np.r_[portafoglio,programma],return_inverse=True)
    inv=inv.ravel()
    giorno,cod=np.divmod(codici,nf)
    ix=indice[giorno]
    vecchie=np.bincount(inv[:len(portafoglio)],weights=lotti[presenti],minlength=len(codici))
    pesi=np.bincount(inv[len(portafoglio):],weights=(w[hh]*quote[hh,:1])[ammessi],minlength=len(codici))
    px=p['pc'][giorno,cod]
    assert (px>0).all() and np.isfinite(px).all()
    obiettivo=np.floor(.95*capitale[giorno]*pesi/px)
    quasi=(vecchie>0)&(obiettivo>0)&(abs(obiettivo-vecchie)*px<.01*capitale[giorno])
    obiettivo[quasi]=vecchie[quasi]
    # Differenziali delle due componenti principali a ogni proposta iniziale.
    dk=indice[k]
    delta=(obiettivo-vecchie)*px
    def principale(segno,nomi,controvalore):
        valore=delta*segno
        ottimo=np.zeros(len(giorni))
        np.maximum.at(ottimo,ix,valore)
        primo=np.full(len(giorni),nf)
        np.minimum.at(primo,ix,np.where(valore==ottimo[ix],cod,nf))
        assert np.array_equal(primo[dk],nomi)
        assert np.allclose(ottimo[dk],controvalore,atol=1.e-7,rtol=0.)
    principale(-1,a,z[:,5]);principale(1,b,z[:,6])
    # La sospensione del solo indice passivo può ridurre il saldo netto.
    ib=(indice[tm]>=0)&(jm==bm)
    ind=np.bincount(tm[ib],weights=lotti[ib],minlength=n)[k]
    pw=np.sum(np.where(ids[h]==bm,w[h],0.),1)*quote[h,0]+quote[h,1]
    bp=p['pc'][k,bm]
    assert ((bp>0)|((pw==0)&(ind==0))).all()
    bp=np.where(bp>0,bp,1.)
    qi=np.floor(.95*capitale[k]*pw/bp)
    indice_delta=(qi-ind)*bp
    indice_delta[(qi>0)&(ind>0)&(abs(indice_delta)<.01*capitale[k])]=0.
    totale=np.bincount(ix,weights=delta,minlength=len(giorni))[dk]+indice_delta
    assert (totale>=-.05*capitale[k]-1.e-7).all()
    # Giorni consecutivi dall'azione iniziale, senza proseguire dopo allarmi.
    pair=np.unique(np.c_[data,asta],axis=0)
    if len(pair):
        counts=np.unique(pair[:,0],return_counts=True)[1]
        assert np.array_equal(pair[:,1]-pair[:,0],np.arange(len(pair))-np.repeat(np.cumsum(counts)-counts,counts))
        altre=pair[:,1]>pair[:,0]
        allarmi=np.unique(np.r_[t[stop],u[allarme]])
        assert not np.isin(pair[altre,1]-1,allarmi).any()
        assert not np.isin(pair[altre,1],k).any()
    # Ogni componente diversa dall'indice deve essere presente nella traccia.
    pos=np.searchsorted(codici,asta*nf+tit)
    sel=np.isin(giorno,asta)
    assert np.array_equal(np.sort(pos),np.flatnonzero(sel))
    assert np.array_equal(codici[pos],asta*nf+tit)
    assert np.array_equal(prima,vecchie[pos]) and np.array_equal(pieno,obiettivo[pos])
    orig=np.searchsorted(codici,data*nf+tit)
    assert np.array_equal(codici[orig],data*nf+tit)
    assert np.allclose(pesi[orig],pesi[pos],rtol=0.,atol=1.e-12)
    assert np.array_equal(iniz,vecchie[orig]) and np.array_equal(ob,obiettivo[orig])
    fq=fraz[np.searchsorted(k,data)]
    # Passi interi. Per 81 quote il 25% comporta 20 quote in entrambe le direzioni.
    quarti=(4*fq).astype(int)
    passi=quarti*np.abs(ob-iniz)//4
    assert np.array_equal(lim,iniz+np.sign(ob-iniz)*passi)
    assert np.all((lim>=np.minimum(ob,iniz))&(lim<=np.maximum(ob,iniz)))
    # Si cammina verso il limite iniziale senza oltrepassare il piano attuale.
    assert (np.sign(prima-iniz)*np.sign(ob-iniz)>=0).all()
    assert (abs(prima-iniz)<=abs(lim-iniz)).all()
    residuo=lim-prima
    passo=np.where(np.sign(residuo)==np.sign(pieno-prima),
                    np.sign(residuo)*np.minimum(abs(residuo),abs(pieno-prima)),0)
    assert np.array_equal(eff,prima+passo)
    # Per le aste iniziali a 100% il piano non viene modulato.
    da_fare=obiettivo-vecchie
    da_fare[pos]=passo
    filtro=(indice[t]>=0)&~stop&(j!=bm)
    movimenti=np.zeros(len(codici))
    kk=t[filtro]*nf+j[filtro]
    idx=np.searchsorted(codici,kk)
    assert np.array_equal(codici[idx],kk)
    movimenti[idx]=q[filtro]
    capienza=np.where(p['ok'][giorno,cod],np.floor(parte*np.nan_to_num(
                    np.minimum(p['med'][giorno,cod],p['vol'][giorno,cod]))),0.)
    assert (capienza>=0).all()
    # Importo esatto per le vendite, tetto per gli acquisti soggetti a cassa e prezzo.
    attese=np.minimum(0.,np.maximum(-capienza,da_fare))
    assert np.array_equal(np.minimum(0.,movimenti),attese)
    assert (np.maximum(0.,movimenti)<=np.maximum(0.,da_fare)).all()
    numeri={label:int((fraz==i/4).sum()) for i,label in enumerate(QUOTE)}
    assert sum(numeri.values())==len(k)
    return dict(eventi=len(k),**numeri,vincoli=len(asta),vincoli_giorni=len(pair),
                ridotte_volumi=int((attese[pos]>np.minimum(0.,passo)).sum()))
