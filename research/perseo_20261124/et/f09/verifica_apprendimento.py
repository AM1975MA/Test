"""Revisione separata dei segnali F08, senza invocare il motore della prova."""
import os
for nome in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[nome]='1'
import sys, warnings
from pathlib import Path
import numpy as np
import pandas as pd

assert __debug__
AREE=('TR','USA','EU')
GRUPPI=['FULL']+[f'{i:02d}{s}' for i in range(1,16) for s in 'AB']
ALFA=(.1,.01,1.)
EPS=1e-10

def uguali(a,b):
    if not np.array_equal(a,b):
        raise AssertionError('Disallineamento di indici o calendario')

def vicini(a,b,tol=EPS):
    a,b=np.asarray(a),np.asarray(b)
    assert a.shape==b.shape
    scarto=np.max(np.abs(a-b),initial=0.)
    assert scarto<tol,scarto
    return scarto

def carica(f):
    with np.load(f,allow_pickle=False) as z:
        return dict(z)

def indicatori(x):
    """Finestra fisica di 127 righe. Le sospensioni non sono sedute a rendimento nullo."""
    assert len(x)==127
    visto=np.isfinite(x)
    n=visto.sum(axis=0)
    d=np.diff(x,axis=0)
    dense=visto[-1]&(np.isfinite(d).sum(axis=0)>=100)
    altre=visto[-1]&~dense&(n>=21)&visto[:8].any(axis=0)
    qualita=np.ones(x.shape[1])
    qualita[altre]=np.sqrt(n[altre]/127.)
    extra=np.flatnonzero(altre)
    z=x.copy()
    # Per gli strumenti con poche osservazioni si colmano gli intervalli solo
    # per calcolare gli estremi. Ogni ritorno osservato pesa per la sua durata.
    if len(extra):
        righe=np.arange(127)[:,None]
        iniziale=np.argmax(visto[:,extra],axis=0)
        obs=np.maximum.accumulate(np.where(visto[:,extra],righe,iniziale),axis=0)
        z[:,extra]=x[obs,extra]
        eta=np.diff(obs,axis=0)
        d[:,extra]=np.diff(z[:,extra],axis=0)/np.sqrt(np.where(eta,eta,np.nan))
    with warnings.catch_warnings():
        warnings.simplefilter('ignore',RuntimeWarning)
        quota=(d[-63:]>0).mean(axis=0)
        quota[extra]=np.nanmean(np.where(np.isfinite(d[-63:,extra]),d[-63:,extra]>0,np.nan),axis=0)
        v=np.stack([z[-1]-z[-1-k] for k in (5,21,63,126)]+[
            np.nanstd(d[-21:],axis=0),np.nanstd(d,axis=0),
            z[-1]-np.nanmax(z[-63:],axis=0),
            np.sqrt(np.nanmean(np.minimum(d,0.)**2,axis=0)),quota],axis=1)
    return dense,dense|altre,qualita,v

def rango(v,riferimento):
    """Trasformazione comune tramite conteggi a sinistra e a destra dei pareggi."""
    ok=np.isfinite(v)
    ref=np.sort(v[ok&riferimento])
    r=np.zeros(len(v))
    if len(ref):
        sx=np.searchsorted(ref,v[ok],side='left')
        dx=np.searchsorted(ref,v[ok],side='right')
        r[ok]=np.sqrt(3)*((sx+dx+1)/(len(ref)+1)-1)
    return r

def pannello(x,keep):
    d,a,q,v=x
    ids=np.flatnonzero(a&keep)
    mat=np.column_stack([rango(c[ids],d[ids]) for c in v.T])
    return ids,d[ids],q[ids],mat

def coorte(finestra,ind,j):
    ids,dense,_,X=ind
    assert len(finestra)==22
    ret=finestra[-1,ids]-finestra[0,ids]
    validi=dense&np.isfinite(ret)
    n=int(validi.sum())
    if n<=10:return None
    y=rango(ret[validi],np.ones(n,bool))
    features=X[validi]
    features=features-features.mean(axis=0)
    assert np.isfinite(y).all() and np.isfinite(features).all()
    # Codifica delle osservazioni mediante QR ridotta, con peso totale unitario per coorte.
    R=np.linalg.qr(np.column_stack([features,y])/np.sqrt(n),mode='r')
    return j,n,R

def fit(coorti,pesi,alfa):
    assert len(coorti)>=12 and len(coorti)==len(pesi)
    assert np.min(pesi)>=0 and abs(np.sum(pesi)-1)<1e-12
    R=np.vstack([q[2]*np.sqrt(w) for q,w in zip(coorti,pesi)])
    B=np.vstack([R,np.column_stack([np.sqrt(alfa)*np.eye(9),np.zeros(9)])])
    return np.linalg.lstsq(B[:,:9],B[:,9],rcond=None)[0]

def confronta_ordini(scores,ids,coppie):
    """Ordine stabile. Solo parità numeriche documentate possono divergere negli ID."""
    ind=np.argsort(-scores,axis=0,kind='stable')[:2].T
    assert np.isin(coppie,ids).all() and (coppie[:,0]!=coppie[:,1]).all()
    if not np.array_equal(ids[ind],coppie):
        selezionati=np.searchsorted(ids,coppie)
        c=np.arange(len(coppie))[:,None]
        vicini(scores[ind,c],scores[selezionati,c])
    return int(np.count_nonzero(ids[ind]!=coppie))

def dati_area(radice,area,univ):
    with np.load(radice/f'Perseo_F29/frozen/corrette/{area}.npz') as raw:
        nomi=raw['names']
        uguali(nomi,univ.ticker.to_numpy())
        assert univ.ticker.is_unique
        giorni=raw['dates']
        assert np.all(giorni[1:]>giorni[:-1])
        partenza=np.searchsorted(giorni,np.datetime64('2020-01-02'))
        ultimo=np.searchsorted(giorni,np.datetime64('2026-11-02'))
        close=raw['close'][:ultimo]
        log=np.log(close)
        calendario=giorni[partenza:ultimo]
    mesi=calendario.astype('datetime64[M]')
    mo=np.r_[0,np.flatnonzero(mesi[1:]!=mesi[:-1])+1,len(mesi)]
    uguali(mesi[mo[:-1]],np.arange('2020-01','2026-11',dtype='datetime64[M]'))
    return partenza,mo,calendario,log

def base_f02(dati,radice,area,g,keep,bank):
    import hashlib
    offset,mo,cal,log=dati
    z=radice/f'F02/privato/pred_{g}_{area}.npz'
    assert hashlib.sha256(z.read_bytes()).hexdigest()==FIRME[z.name]
    pp=carica(z)
    ww=carica(radice/f'W17/privato/{g}/{area}_ridge.npz')
    uguali(pp['keep'],keep)
    uguali(pp['days'][:-1],cal)
    assert pp['days'][-1]==np.datetime64('2026-11-02')
    uguali(pp['mo'],mo)
    assert pp['ends'][0]==0 and pp['ends'][-1]==len(pp['ids'])==len(pp['scores'])
    attese=mo[:-1]+1
    storico=[]
    casi=[]
    k=0
    n_righe=0
    err_s=err_b=pareggi=0
    pannelli=[pannello(m,keep) for m in bank]
    for i,day in enumerate(attese):
        # Una coorte è visibile soltanto quando il suo esito ha almeno cinque sedute.
        while k<i and day-attese[k]>=26:
            j=attese[k]
            esito=coorte(log[offset+j:offset+j+22],pannelli[k],j)
            if esito is not None:
                storico.append(esito)
                n_righe+=esito[1]
            k+=1
        if len(storico)<12:continue
        pos=len(casi)
        ids,dense,q,X=pannelli[i]
        last=storico[-1][0]+21
        uguali(ww['timing'][pos],[offset+day,offset+last,len(storico)])
        assert ww['I'][pos]==day and day-last>=5
        uguali(pp['audit'][pos,:8],[i,day,len(storico),n_righe,last,day-last,dense.sum(),len(ids)])
        sl=slice(*pp['ends'][pos:pos+2])
        uguali(pp['ids'][sl],ids)
        peso=np.full(len(storico),1./len(storico))
        beta=np.array([fit(storico,peso,a) for a in ALFA])
        err_b=max(err_b,vicini(beta,ww['betas'][pos]),vicini(beta,pp['beta'][pos,:,:9]))
        s=(X@beta.T)*q[:,None]
        pareggi+=confronta_ordini(s[dense],ids[dense],ww['pair'][pos])
        pareggi+=confronta_ordini(s,ids,pp['top'][pos,0])
        err_s=max(err_s,vicini(s[:,0],pp['scores'][sl,0]))
        casi.append((i,day,len(storico)))
    assert len(casi)==len(pp['audit'])==len(ww['I'])
    controllo=dict(area=area,gruppo=g,revisioni=len(casi),proiezioni=len(pp['ids']),
                   errore_coef=err_b,errore_score=err_s,ID_in_parita=pareggi,
                   attesa_minima=int(pp['audit'][:,5].min()))
    return casi,storico,pannelli,controllo,pp['top'][:,0,0],pp['scores'][:,0]

def esegui(radice,orig,uscite,area,gruppi):
    global FIRME
    FIRME={Path(riga.split()[1]).name:riga.split()[0]
           for riga in (radice/'F02/privati.sha256').read_text().splitlines() if 'pred_' in riga}
    univ=pd.read_csv(radice/'W17/privato/universo.csv',keep_default_na=False)
    univ=univ[univ.market==area].reset_index(drop=True)
    dati=dati_area(radice,area,univ)
    offset,mo,cal,log=dati
    with np.load(orig/f'run/{area}_piani.npz') as z:
        uguali(z['days'][:-1],cal)
        uguali(z['mo'],mo)
        indice=int(z['ix'][int(z['bm'])])
    bank=[indicatori(log[h-127:h]) for h in offset+mo[:-1]+1]
    for g in gruppi:
        keep=np.ones(len(univ),bool) if g=='FULL' else univ[g].to_numpy(dtype=bool)
        if g!='FULL':
            altro=g[:-1]+('B' if g[-1]=='A' else 'A')
            uguali(~keep,univ[altro].to_numpy())
        casi,storico,pannelli,controllo,top_R,score_R=base_f02(dati,radice,area,g,keep,bank)
        sorgente=uscite/f'{area}_{g}_fit.npz'
        yield revisione(sorgente,indice,dati,casi,storico,pannelli,controllo,top_R,score_R)

def stato(prezzi,indice,pannello_mese):
    assert len(prezzi)==127
    benchmark=prezzi[:,indice]
    diff=np.diff(benchmark)
    recente=diff[-21:]
    crescita=benchmark[-1]-benchmark[-64]
    ids,dense,_,_=pannello_mese
    rel=prezzi[-1,ids[dense]]-prezzi[-22,ids[dense]]
    rel=rel[np.isfinite(rel)]
    return [int(crescita>0) if np.isfinite(crescita) else -1,
            int(np.std(recente[np.isfinite(recente)])>np.std(diff[np.isfinite(diff)]))
                 if np.isfinite(recente).any() else -1,
            int(np.sum(rel>0)*2>len(rel)) if len(rel) else -1]

def voto(finestra,ids,scores,coppie):
    assert len(finestra)==22
    target=finestra[-1]-finestra[0]
    if not np.isfinite(target[coppie]).all():return None
    ammesse=np.isfinite(target[ids])
    n=ammesse.sum()
    assert n>1
    # Correlazione dei ranghi medi, senza dipendenza dal rango calcolato nella prova.
    v=np.column_stack([target[ids][ammesse],scores[ammesse]])
    r=pd.DataFrame(v).rank(method='average').to_numpy()
    c=r-r.mean(axis=0)
    lunghezze=np.linalg.norm(c,axis=0)
    if np.min(lunghezze)==0:return None
    u=c/lunghezze
    ic=u[:,0]@u[:,1:]
    rel=2*c[:,0]/(n-1)
    coppia=rel[np.searchsorted(ids[ammesse],coppie)].mean(axis=1)
    return (ic+coppia)/2

def revisione(sorgente,indice,dati,casi,storico,pannelli,controllo,top_R,score_R):
    z=carica(sorgente)
    offset,mo,cal,log=dati
    mesi=np.array([caso[0] for caso in casi])
    giorni=mo[:-1]+1
    uguali(mesi,z['t'])
    uguali(giorni[mesi],z['h'])
    n=len(mesi)
    for k,forma in [('coef',(n,5,9)),('coppie',(n,5,2)),('pesi',(n,5,82)),
                    ('stato',(82,3)),('scelta',(n,)),('ends',(n+1,)),('validazione',(n,82))]:
        assert z[k].shape==forma,k
    assert z['score'].shape==(len(z['ids']),5)
    assert np.isfinite(z['score']).all()
    diretto=vicini(z['score'][:,0],score_R)
    diff_R=0
    assert z['validazione'].dtype.kind=='b'
    assert z['ends'][0]==0 and z['ends'][-1]==len(z['ids'])
    regimi=np.asarray([stato(log[h-127:h],indice,pannelli[t]) for t,h in enumerate(giorni+offset)])
    uguali(regimi,z['stato'])
    history=np.searchsorted(giorni,[q[0] for q in storico])
    uguali(giorni[history],[q[0] for q in storico])
    assert np.all(np.diff(history)>0)
    validi=[]
    ultimo=0
    minimo=999
    e_coef=e_score=e_w=0.
    totale=0
    scelta_stimata=0
    for p,(i,h,n_stime) in enumerate(casi):
        # Secondo ciclo temporale. Si rileggono soltanto i pronostici maturati,
        # e nessuna etichetta successiva a h-5 entra in questo blocco.
        while ultimo<p and z['h'][ultimo]+26<=h:
            j=mesi[ultimo]
            h0=offset+giorni[j]
            sl=slice(*z['ends'][ultimo:ultimo+2])
            v=voto(log[h0:h0+22],z['ids'][sl],z['score'][sl,:4],z['coppie'][ultimo,:4])
            if v is not None:validi.append((j,v))
            ultimo+=1
        date=[r[0] for r in validi[-12:]]
        uguali(date,np.flatnonzero(z['validazione'][p]))
        vincitore=0
        if date:
            minimo=min(minimo,h-giorni[date[-1]]-21)
            assert minimo>=5
        if len(date)>=6:
            voti=np.mean([r[1] for r in validi[-12:]],axis=0)
            vincitore=next(k for k in range(4) if voti.max()-voti[k]<=1e-12)
            scelta_stimata+=1
        assert z['scelta'][p]==vincitore,(p,vincitore,z['scelta'][p])
        sc=slice(*z['ends'][p:p+2])
        ids,dense,qualita,X=pannelli[i]
        uguali(z['ids'][sc],ids)
        emessi=z['score'][sc]
        graduatoria=np.argsort(-emessi,axis=0,kind='stable')[:2].T
        uguali(ids[graduatoria],z['coppie'][p])
        diff_R+=confronta_ordini(emessi[:,:1],ids,top_R[p:p+1])
        for dati_mese in (z['pesi'][p],z['coef'][p],z['coppie'][p],emessi.T):
            uguali(dati_mese[4],dati_mese[vincitore])
        j=history[:n_stime]
        assert n_stime>=12 and np.all(giorni[j]+26<=h)
        assert np.all(z['pesi'][p]>=0)
        uguali(np.flatnonzero((z['pesi'][p]>0).all(axis=0)),j)
        # Esponenti in base due. Il livello corrente è escluso se manca uno dei confronti.
        osservati=(regimi[j]>=0)&(regimi[i]>=0)
        scarti=np.count_nonzero(osservati&(regimi[j]!=regimi[i]),axis=1)
        eta=(i-j)/12
        W=np.exp2(-np.stack([np.zeros_like(eta),eta,scarti,eta+scarti]))
        W=W/W.sum(axis=1,keepdims=True)
        atteso=np.zeros((4,82))
        atteso[:,j]=W
        e_w=max(e_w,vicini(atteso,z['pesi'][p,:4],1e-12))
        # Stima indipendente. Ogni data ha peso W e ciascuna osservazione peso W/n.
        coefs=np.stack([fit(storico[:n_stime],r,.1) for r in W])
        e_coef=max(e_coef,vicini(coefs,z['coef'][p,:4]))
        e_score=max(e_score,vicini((X@coefs.T)*qualita[:,None],emessi[:,:4]))
        totale+=len(date)
    date_stima=cal[giorni[mesi]].astype('datetime64[D]')
    libera=z['validazione'].sum(axis=1)>=6
    esce=z['scelta']!=0
    assert np.sum(libera)==scelta_stimata and not np.any(esce&~libera)
    controllo.update(prima_stima=str(date_stima[0]),prima_scelta_A=str(date_stima[libera][0]) if libera.any() else '',
                     prima_diversa_R=str(date_stima[esce][0]) if esce.any() else '')
    for k,m in enumerate('RDGC'):
        controllo['scelte_'+m]=int(np.sum((z['scelta']==k)&libera))
        controllo['scelte_2021_'+m]=int(np.sum((z['scelta']==k)&(date_stima.astype('datetime64[Y]')==np.datetime64('2021'))))
    return dict(**controllo,scarto_R_F02=diretto,ID_R_F02_in_parita=diff_R,verifiche_A=n,con_almeno_6=scelta_stimata,mesi_validazione=totale,
                attesa_minima_A=minimo,errore_pesi_F08=e_w,errore_coef_F08=e_coef,errore_score_F08=e_score)

if __name__=='__main__':
    radice,orig,uscite,dest=map(Path,sys.argv[1:5])
    records=[]
    for area in AREE:
        records.extend(esegui(radice,orig,uscite,area,GRUPPI))
        print(area,'verificata',flush=True)
    assert len(records)==93
    df=pd.DataFrame(records)
    df.to_csv(dest,index=False,float_format='%.10g')
    print(df[['revisioni','proiezioni','ID_in_parita','verifiche_A','con_almeno_6']].sum())
    print(df.filter(regex='^errore').max())
