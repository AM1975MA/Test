"""Riscontro F21 a partire dalle sole serie di aperture ed esecuzioni."""
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

def stati(p):
    # Finestre di 22 prezzi che terminano alla vigilia di h. Si elaborano
    # i simboli a gruppi per non esaurire la memoria con l'universo TR.
    x=p['op']
    n,j=x.shape
    larg=np.full_like(x,.09,dtype=float)
    accel=np.zeros_like(x,dtype=bool)
    incerto=np.ones_like(accel)
    negativo=np.ones_like(accel)
    for start in range(0,j,48):
        sel=slice(start,start+48)
        y=x[:-1,sel]
        valido=p['ok'][:-1,sel] & (y>0)&np.isfinite(y)
        finestre=sliding_window_view(y,22,axis=0)
        arriva=sliding_window_view(valido,22,axis=0).all(-1)
        with np.errstate(divide='ignore',invalid='ignore'):
            m=finestre[:,:,-1]/finestre[:,:,0]-1.
            b=finestre[:,:,-1]/finestre[:,:,-6]-1.
            g=np.diff(finestre,axis=2)/finestre[:,:,:-1]
            v=np.std(g,axis=2,ddof=0)
        larg[22:,sel]=np.where(arriva,np.clip(3.*v,.065,.13),.09)
        accel[22:,sel]=arriva&(m>=.1)&(b>m*5./21.)
        negativo[22:,sel]=~arriva|(m<=0.)
        incerto[22:,sel]=negativo[22:,sel]|(v>.025)
    incerto|=negativo[:,int(p['bm']),None]
    return larg,incerto,accel

def piani(p,serie,Z,memoria,prefisso):
    _,incerto,accel=serie
    ids,w,q=Z
    bm=int(p['bm'])
    n=len(w)
    delta=np.c_[ids,w,q]
    rinnovo=np.r_[True,np.any(delta[:-1]!=delta[1:],axis=1)]
    rinnovo[p['mo']]=True
    ancore=np.flatnonzero(rinnovo)
    t=np.repeat(ancore,np.diff(np.r_[ancore,n]))
    h=np.minimum(ids,incerto.shape[1]-1)
    limita=incerto[t[:,None],h] & (ids!=bm) & (w>0)
    deroga=accel[t[:,None],h]
    risultati={}
    mensili={'S':(1,1.),'M':(2,.65),'F':(2,.40),'C':(2,None),'T':(3,None),'V':(4,None)}
    mese=np.minimum(len(p['mo'])-2,np.searchsorted(p['mo'],np.arange(n),'right')-1)
    for k in 'SMFCTVAP':
        base=f'{prefisso}_{k}_'
        esterno,stile,cap=[memoria[base+l] for l in ('w','stile','cap')]
        assert stile.shape==cap.shape==(n,) and esterno.shape==w.shape
        assert np.isin(stile,np.arange(5)).all() and np.isin(cap,[.40,.65,1.]).all()
        assert np.array_equal(stile,stile[p['mo'][mese]])
        assert np.array_equal(cap,cap[p['mo'][mese]])
        if k in mensili:
            s,a=mensili[k]
            assert (stile==s).all()
            if a is not None:assert (cap==a).all()
            if k in 'TV':assert np.array_equal(cap,risultati['C'][2])
        else:
            assert np.array_equal(cap,np.where(stile<=1,1.,risultati['C'][2]))
            assert (stile[mese<13]==0).all()
        if k=='C':assert (cap[mese<13]==1.).all()
        agisci=limita&~(deroga&(stile[:,None]==4))
        atteso=w*np.where(agisci,cap[:,None],1.)
        assert np.allclose(esterno,atteso,atol=1.e-14,rtol=0.)
        risultati[k]=(esterno,stile,cap)
    return risultati

def cumulata(p,serie,stile,entrate,h,k,j,base):
    # L'apertura della posizione viene dal registro, non dalla traccia degli stop.
    n=len(p['days'])
    larg,incerto,accel=serie
    codice=entrate[np.searchsorted(entrate,j*n+k,side='right')-1]
    assert np.array_equal(codice//n,j)
    u=codice%n
    assert (u<=k).all()
    usa=(stile[h]>0)&(j!=p['bm'])&(u<k)
    amp=np.minimum(.18,larg[h,j]*np.where((stile[h]==4)&accel[h,j],1.5,1.))
    picco=np.where(k-u<=5,p['op'][u,j],0.)
    for r in range(5):
        z=p['pc'][np.maximum(k-r,0),j]
        picco=np.fmax(picco,np.where((k-r)>u,z,0.))
    soglia=np.where(usa,np.maximum(base,picco*(1.-amp)),base)
    extra=soglia>base
    basso=p['lo'][k,j]
    unico=(p['op'][k,j]>base)&~((basso>0)&(basso<=base))&extra
    dati=np.column_stack([h,k,j,u,picco,amp,base,soglia,unico])
    return soglia,extra,dati

def traccia(p,tr,prev):
    # Due fonti possibili per lo stesso allarme: movimento eseguito e
    # posizione residua al termine della seduta. Si conta la loro unione.
    righe=np.concatenate(prev)
    assert tr.ndim==2 and tr.shape[1]==9 and np.isfinite(tr).all()
    chiave=righe[:,1]*len(p['ix'])+righe[:,2]
    unique,idx,inversa=np.unique(chiave,return_index=True,return_inverse=True)
    conferma=righe[idx]
    assert np.array_equal(conferma[inversa.ravel()],righe)
    assert tr.shape==conferma.shape
    assert np.array_equal(tr[:,:4],conferma[:,:4])
    assert np.array_equal(tr[:,8],conferma[:,8])
    assert np.allclose(tr[:,4:8],conferma[:,4:8],atol=1.e-10,rtol=1.e-12)
    return len(tr),int(tr[:,8].sum())

def parziali(p,serie,stile,z,ids,w,quote,cap,ritardo,inizio,parte,tm,jm,lotti,capitale,
             t,j,q,stop,urgente):
    _,incerto,accel=serie
    assert z.ndim==2 and z.shape[1]==8 and np.isfinite(z).all()
    assert np.array_equal(z[:,:7],z[:,:7].astype(int))
    h,k,a,b,prima,target,rimaste=z[:,:7].T.astype(int)
    n=len(p['days'])
    bm=int(p['bm'])
    assert (np.diff(k)>0).all() and ((h>=inizio)&(k<n-1)).all()
    assert np.array_equal(h,k-ritardo)
    assert (a!=b).all() and (a!=bm).all() and (b!=bm).all()
    assert np.allclose(z[:,7],capitale[k],rtol=0.,atol=1.e-7)
    assert np.all(cap[h]>=1.-1.e-12)
    assert np.isin(stile[h],[3,4]).all()
    assert np.where(stile[h]==3,incerto[h,b],~accel[h,b]&(incerto[h,b]|accel[h,a])).all()
    assert not np.isin(k,t[urgente]).any()
    riga=np.full(n,-1)
    riga[k]=np.arange(len(k))
    filtra=riga[tm]>=0
    pos=[{} for _ in k]
    for i,f,u in zip(riga[tm[filtra]],jm[filtra],lotti[filtra]):
        pos[i][f]=u
    for i,(hh,kk,aa,bb) in enumerate(zip(h,k,a,b)):
        obiettivi={}
        for f,peso in zip(ids[hh],w[hh]):
            if peso>0:obiettivi[f]=obiettivi.get(f,0.)+peso*quote[hh,0]
        if quote[hh,1]>0:obiettivi[bm]=obiettivi.get(bm,0.)+quote[hh,1]
        delta={}
        for f in pos[i].keys()|obiettivi.keys():
            px=p['pc'][kk,f]
            old=pos[i].get(f,0.)
            nuovo_target=np.floor(.95*capitale[kk]*obiettivi.get(f,0.)/px)
            valore=(nuovo_target-old)*px
            delta[f]=0. if old and nuovo_target and abs(valore)<.01*capitale[kk] else valore
        # Un blocco dell'indice passivo può solo ridurre il saldo degli acquisti.
        assert sum(delta.values())>=-.05*capitale[kk]-1.e-7
        attivi=delta.keys()-{bm}
        assert aa==min(attivi,key=lambda f:(delta[f],f)) and delta[aa]<0
        assert bb==min(attivi,key=lambda f:(-delta[f],f)) and delta[bb]>0
        assert prima[i]==pos[i][aa]
        assert abs(delta[aa]-(target[i]-prima[i])*p['pc'][kk,aa])<1.e-7
    tenute=np.minimum((prima-target)//2,np.floor(.25*capitale[k]/p['pc'][k,a]))
    assert np.array_equal(rimaste,tenute) and (rimaste>0).all()
    maxvol=parte*np.nan_to_num(np.minimum(p['med'][k,a],p['vol'][k,a]))
    vendute=np.where(p['ok'][k,a],np.minimum(np.floor(maxvol),prima-target-rimaste),0.)
    eseguiti=(riga[t]>=0)&(~stop)&(j==np.r_[a,-1][riga[t]])
    assert np.array_equal(vendute,np.bincount(riga[t[eseguiti]],weights=-q[eseguiti],minlength=len(k)))
    return len(z),int((vendute<prima-target-rimaste).sum())
