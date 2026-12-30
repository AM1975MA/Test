"""Verifica dei saldi, delle esecuzioni e delle misure F20 senza chiamare il simulatore.
Contabilità per eventi adattata dai verificatori indipendenti di F17, F18 e F19.
"""
from contextlib import ExitStack
import os
for var in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[var]='1'
import csv
from pathlib import Path
import sys
import numpy as np

GRUPPI=['FULL']+[f'{j:02}{a}' for j in range(1,16) for a in 'AB']
SCENARI=['c1','c2','s1','s2']
INIZIALE=10000.
assert __debug__, 'Eseguire con le asserzioni attive'

def assert_same(x,y):
    assert np.array_equal(x,y)

def calendario(p):
    d=p['days'].astype('datetime64[D]')
    assert np.all(d[1:]>d[:-1])
    mesi=d.astype('datetime64[M]')
    m=np.flatnonzero(np.r_[True, mesi[1:]!=mesi[:-1]])
    assert_same(mesi[m], np.arange('2020-01','2026-12', dtype='datetime64[M]'))
    assert_same(m,p['mo'])
    assert m[-1]==len(d)-1 and str(d[-1])=='2026-11-02'
    assert np.all(np.diff(p['ix'])>0)
    return d,m

def intervalli(t,j,q,n):
    # Somme cumulative per titolo, con ordinamento stabile anche per stop in giornata.
    perm=np.argsort(j,kind='stable')
    nomi=j[perm]
    giorni=t[perm]
    primo=np.r_[True,nomi[1:]!=nomi[:-1]]
    cumulata=np.cumsum(q[perm])
    base=np.r_[0.,cumulata[:-1]][primo]
    residuo=cumulata-base[primo.cumsum()-1]
    assert (residuo>=0).all()
    dopo=np.empty_like(q)
    dopo[perm]=residuo
    # Quote di fine seduta valide dall'apertura seguente fino alla variazione successiva inclusa.
    ultimo=np.where(np.r_[primo[1:],True],n-1,np.r_[giorni[1:],n-1])
    durata=np.where(residuo>0,ultimo-giorni,0)
    quale=np.repeat(np.arange(len(t)),durata)
    offset=np.cumsum(durata)-durata
    data=giorni[quale]+1+np.arange(len(quale))-offset[quale]
    return dopo,data,nomi[quale],residuo[quale]

def riacquisto(p,ritardo,inizio,scadenza,soglia,j,nuovo):
    # La conferma memorizzata alla riga u riguarda una chiusura due sedute dopo.
    # Per un ordine al giorno k, il dato più recente consentito è k-ritardo-1.
    entro=nuovo<scadenza
    for i in np.flatnonzero(entro):
        allarme=inizio[i]
        minimo=max(allarme+(4 if scadenza[i]-allarme==7 else 2),allarme+ritardo+2,ritardo+3)
        piano=nuovo[i]-ritardo
        assert piano>allarme and nuovo[i]>=minimo
        assert (p['conf'][minimo-ritardo-3:piano-2,j[i]]>=soglia[i]).any()
    return int(entro.sum())

def rotazioni(p,ids,w,quote,cap,z,tm,jm,lotti,cassa,capitale,t,j,nuovo):
    # Le quote a inizio asta sono calcolate dagli intervalli fra eseguiti.
    # Il profitto del detenuto si riferisce all'ultima apertura da posizione zero.
    h,k,a,b=z[:,:4].T.astype(int)
    n=len(p['days'])
    bm=int(p['bm'])
    assert (a!=b).all() and (a!=bm).all() and (b!=bm).all()
    assert np.allclose(z[:,4],capitale[k],rtol=0.,atol=1.e-7)
    assert np.allclose(z[:,7],cassa[k],rtol=0.,atol=1.e-7)
    assert np.all(cap[h]>=1.-1.e-12)
    aperture=np.sort(j[nuovo]*n+t[nuovo])
    ultima=aperture[np.searchsorted(aperture,a*n+k)-1]
    assert_same(ultima//n,a)
    assert (ultima%n<k).all()
    assert np.allclose(z[:,8],p['pc'][k,a]/p['op'][ultima%n,a]-1.,rtol=0.,atol=1.e-10)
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
        # Un eventuale blocco dell'indice passivo può solo ridurre il saldo degli acquisti.
        assert sum(delta.values())>=-.05*capitale[kk]-1.e-7
        attivi=delta.keys()-{bm}
        assert aa==min(attivi,key=lambda f:(delta[f],f)) and delta[aa]<0
        assert bb==min(attivi,key=lambda f:(-delta[f],f)) and delta[bb]>0
        assert abs(z[i,5]+delta[aa])<1.e-7 and abs(z[i,6]-delta[bb])<1.e-7

def sospensioni(k,durate,attese,ritardo,inizio,n,t,stop,allarmi):
    # L'attesa effettiva di ogni singola rotazione deve essere un prefisso
    # consecutivo di quella concessa. Un'altra decisione inizia un nuovo episodio.
    assert k.ndim==1 and k.shape==durate.shape and (np.diff(k)>0).all()
    assert np.all((k>=inizio+ritardo)&(k<n-1))
    assert np.isin(durate,[0,1,3,5]).all()
    assert attese.ndim==1 and (np.diff(attese)>0).all()
    assert ((attese>=inizio+ritardo)&(attese<n-1)).all()
    appartenenza=np.searchsorted(k,attese,'right')-1
    assert (appartenenza>=0).all()
    eff=np.bincount(appartenenza,minlength=len(k))
    assert (eff<=durate).all()
    assert_same(eff>0,durate>0)
    offset=np.repeat(np.cumsum(eff)-eff,eff)
    assert_same(attese,k[appartenenza]+np.arange(len(attese))-offset)
    assert not np.isin(t[~stop],attese).any()
    prosegue=attese[attese>k[appartenenza]]
    assert not np.isin(prosegue-1,allarmi).any()
    return eff

def requisiti(p,azioni,attese,z,regola,sc,inizio):
    # La prima stima richiede dodici rotazioni interne con orizzonte maturato
    # e cinque sedute di separazione, sulla simulazione Z del ritardo ordinario.
    assert z.ndim==2 and z.shape[1]==9 and np.isfinite(z).all()
    assert (np.diff(z[:,1])>0).all()
    assert_same(z[:,0],z[:,1]-int(sc[1]))
    giorno_piano=azioni[:,0]
    apertura_mese=p['mo'][np.searchsorted(p['mo'],giorno_piano,'right')-1]
    assert regola in F20
    assert_same(azioni[:,0],azioni[:,1]-int(sc[1]))
    assert (giorno_piano>=inizio).all()
    pronte=np.searchsorted(z[:,1]+15,apertura_mese,'right')>=12
    if regola!='B':
        # Solo gli eventi in mesi nei quali c'erano già dodici esiti
        # possono produrre una previsione utilizzabile per l'errore recente.
        mesi_interni=p['mo'][np.searchsorted(p['mo'],z[:,0],'right')-1]
        stimate=np.searchsorted(z[:,1]+15,mesi_interni,'right')>=12
        pronte &= np.searchsorted(z[stimate,1]+15,apertura_mese,'right')>=8
    assert (azioni[~pronte,9]==0).all()
    if sc[0]=='c' and regola!='P' and not inizio:
        primo=attese[0] if len(attese) else len(p['days'])
        assert_same(azioni[azioni[:,1]<=primo,:9],z[z[:,1]<=primo])

def differimenti(eventi,p,ids,w,quote,cap,inizio,ritardo,tm,jm,lotti,cassa,capitale,
                 t,j,nuovo,stop,allarmi,v,a):
    k,z,attese,refv,refa=eventi
    assert z.ndim==2 and z.shape[1]==10 and np.isfinite(z).all()
    assert_same(z[:,:4],z[:,:4].astype(int))
    assert_same(attese,attese.astype(int))
    attese=attese.astype(int)
    h,aste=z[:,:2].T.astype(int)
    assert_same(h,aste-ritardo)
    n=len(p['days'])
    rit=z[:,9]
    assert k in F20
    eff=sospensioni(aste,rit,attese,ritardo,inizio,n,t,stop,allarmi)
    rotazioni(p,ids,w,quote,cap,z,tm,jm,lotti,cassa,capitale,t,j,nuovo)
    assert np.all(cap[attese-ritardo]>=1.-1.e-12)
    # Stabilità della parte attiva per ogni seduta consecutiva di rinvio.
    # Sono escluse le variazioni di un codice a peso nullo e le permutazioni.
    prosegue=np.setdiff1d(attese,aste)-ritardo
    if len(prosegue):
        def attivi(hh):
            return sorted((f,peso*quote[hh,0]) for f,peso in zip(ids[hh],w[hh])
                          if peso*quote[hh,0]>0 and f!=int(p['bm']))
        for hh in prosegue:assert attivi(hh)==attivi(hh-1)
    primo=attese[0]-ritardo if len(attese) else n
    comuni=prefisso(v,a,refv,refa,primo,inizio,ritardo)
    return dict(eventi=len(aste),rinvii=int((rit>0).sum()),giorni_previsti=int(rit.sum()),
                giorni_attesi=len(attese),abbreviati=int((eff<rit).sum()),
                stop_in_attesa=int(np.isin(t[stop],attese).sum()),saldi_comuni=comuni)

def conto(p,sc,inizio,ids,w,quote,br,cap,dist,v,a,eventi=None):
    n=len(p['days'])
    ritardo=int(sc[1])
    costo,scarto,parte=(.0015,.001,.1) if sc[0]=='c' else (.003,.005,.01)
    assert v.shape==(n-inizio,) and v[0]==INIZIALE and (v>0).all() and np.isfinite(v).all()
    assert len(a)>0
    t=a['day'].astype(int)
    mondo=a['id'].astype(int)
    assert_same(t,a['day'])
    assert_same(mondo,a['id'])
    j=np.searchsorted(p['ix'],mondo)
    assert_same(p['ix'][j],mondo)
    q,px,fee=(a[k] for k in ('qty','price','fee'))
    stop=a['stop']==1
    compra=q>0
    assert (np.diff(t)>=0).all() and t[0]>=inizio+ritardo and t[-1]<n-1
    assert np.isin(a['stop'],[0,1]).all() and not (stop&compra).any()
    assert np.all((q!=0)&(np.floor(q)==q)&(px>0)&p['ok'][t,j])
    assert np.isfinite(px).all() and np.isfinite(q).all()
    # Nella seduta le vendite ordinarie precedono gli acquisti, poi gli stop.
    fase=np.where(stop,2,compra.astype(int))
    assert np.all((np.diff(t)>0)|(np.diff(fase)>=0))
    op=p['op'][t,j]
    pc=p['pc'][t,j]
    assert (pc>0).all() and np.isfinite(pc).all()
    assert_same(px[compra],op[compra])
    assert (px[compra]<=1.02*pc[compra]).all()
    assert np.max(np.abs(fee-(1.+np.abs(q*px)*costo)))<1.e-9
    h=t-ritardo
    bm=int(p['bm'])
    indice_attivo=((ids==bm)&(w>0)).any(1)&(quote[:,0]>0)
    solo_passivo=(quote[:,1]>0)&~indice_attivo
    ammesso=((ids[h]==j[:,None])&(w[h]>0)).any(1)&(quote[h,0]>0)
    ammesso|=(j==bm)&(quote[h,1]>0)
    protetto=(j==bm)&solo_passivo[h]
    assert not (protetto&stop).any()
    assert ammesso[compra].all()
    # Capienza aggregata per giorno e titolo, incluso un eventuale stop.
    codice=t*len(p['ix'])+j
    assert len(np.unique(codice*2+stop))==len(a)
    blocchi,indice=np.unique(codice,return_inverse=True)
    indice=indice.ravel()
    richieste=np.bincount(indice,weights=np.abs(q))
    capienza=np.floor(parte*np.minimum(p['vol'][t,j],p['med'][t,j]))
    assert np.all(richieste[indice]<=capienza)
    dopo,tm,jm,lotti=intervalli(t,j,q,n)
    nuovo=compra & (dopo==q)
    acquisto_stesso_giorno=np.isin(codice[stop],codice[nuovo])
    ref=np.where(acquisto_stesso_giorno,op[stop],pc[stop])
    distanza=np.where(br[h[stop]],dist[h[stop],mondo[stop]],.055)
    barriera=ref*(1.-distanza)
    minimo=p['lo'][t[stop],j[stop]]
    assert np.all((op[stop]<=barriera)|((minimo>0)&(minimo<=barriera)))
    assert np.allclose(px[stop],np.minimum(op[stop],barriera)*(1.-scarto),atol=1.e-9,rtol=0.)
    assert np.all((dopo[stop]==0)|(richieste[indice[stop]]==capienza[stop]))
    # Rientro successivo a uno stop con eseguito. Il primo acquisto dello stesso
    # titolo viene cercato strettamente dopo la seduta dell'allarme.
    successori=np.flatnonzero(compra)
    successori=successori[np.argsort(j[successori]*n+t[successori])]
    chiedi=j[successori]*n+t[successori]
    def prossimo_acquisto(segnale):
        pos=np.searchsorted(chiedi,j[segnale]*n+t[segnale],side='right')
        giorno=np.r_[chiedi,n*(len(p['ix'])+1)][pos]-j[segnale]*n
        pieno=np.r_[nuovo[successori],True][pos]
        return np.where(giorno<n,giorno,n+10),pieno
    seguente,_=prossimo_acquisto(stop)
    grezzo=np.minimum(op[stop],barriera)
    profondo=grezzo<=.92*ref
    scadenza=t[stop]+np.where(profondo,7,4)
    rientri=riacquisto(p,ritardo,t[stop],scadenza,(grezzo+ref)/2,j[stop],seguente)
    # Regola J. Se alla prima entrata sarebbe scattato il vecchio stop ancorato
    # alla chiusura, ma quello sull'apertura non scatta, gli aumenti di una
    # posizione ancora aperta richiedono la conferma o la scadenza del blocco.
    dist_ingresso=np.where(br[h],dist[h,mondo],.055)
    prima=pc*(1.-dist_ingresso)
    seconda=op*(1.-dist_ingresso)
    minimo=p['lo'][t,j]
    allerta=nuovo & ((op<=prima)|((minimo>0)&(minimo<=prima))) & ~((minimo>0)&(minimo<=seconda))
    allerta &= (op>seconda)&(~protetto)
    segue,riparte=prossimo_acquisto(allerta)
    segue=np.where(riparte,n+10,segue)
    grezzo=np.minimum(op[allerta],prima[allerta])
    scadenza=t[allerta]+np.where(grezzo<=.92*pc[allerta],7,4)
    aumenti=riacquisto(p,ritardo,t[allerta],scadenza,(grezzo+pc[allerta])/2,j[allerta],segue)
    urgente=(~stop)&(~compra)&(px!=op)
    assert np.allclose(px[urgente],op[urgente]*(1.-scarto),atol=1.e-9,rtol=0.)
    # Un allarme con quantità residue a fine giornata deve avere consumato il
    # volume disponibile e va collegato alla prima cessione successiva.
    u=tm-1
    piano=u-ritardo
    chiave=u*len(p['ix'])+jm
    apertura=np.isin(chiave,codice[nuovo])
    base=np.where(apertura,p['op'][u,jm],p['pc'][u,jm])
    soglia=base*(1.-np.where(br[piano],dist[piano,p['ix'][jm]],.055))
    low=p['lo'][u,jm]
    toccato=p['ok'][u,jm]&((p['op'][u,jm]<=soglia)|((low>0)&(low<=soglia)))
    allarme=toccato&~((jm==bm)&solo_passivo[piano])
    consumo=np.zeros(len(u))
    z=np.searchsorted(blocchi,chiave)
    noti=(z<len(blocchi)) & (blocchi[np.minimum(z,len(blocchi)-1)]==chiave)
    consumo[noti]=richieste[z[noti]]
    limite=np.floor(parte*np.fmin(np.nan_to_num(p['med'][u,jm]),np.nan_to_num(p['vol'][u,jm])))
    assert (consumo[allarme]>=limite[allarme]).all()
    # Gli stop con residuo generano un ordine di uscita alla prima seduta con
    # capienza positiva. Verifico data, quantità e prezzo anche dopo un parziale.
    ritentare=allarme|np.isin(chiave,codice[urgente&(dopo>0)])
    cap_domani=np.floor(parte*np.nan_to_num(np.minimum(p['med'][tm,jm],p['vol'][tm,jm])))
    cap_domani=np.where(p['ok'][tm,jm]&(tm<n-1),cap_domani,0.)
    valido=cap_domani>0
    # tm è in ordine cronologico all'interno di ciascuno strumento.
    limite_codice=n*len(p['ix'])
    previsti=np.minimum.accumulate(np.where(valido,jm*n+tm,limite_codice)[::-1])[::-1]
    attesi=np.unique(previsti[ritentare&(previsti//n==jm)])
    effettivi=np.sort(j[urgente]*n+t[urgente])
    assert_same(attesi,effettivi)
    posto=np.searchsorted(jm*n+tm,j[urgente]*n+t[urgente])
    assert_same(-q[urgente],np.minimum(cap_domani[posto],lotti[posto]))
    # Contabilità per eventi, senza riciclare il ricavato della stessa seduta negli acquisti.
    residua=INIZIALE-np.cumsum(q*px+fee)
    assert residua.min()>=-1.e-7
    cassa=np.r_[INIZIALE,residua][np.searchsorted(t,np.arange(n),side='left')]
    # Una richiesta d'acquisto non può portare il numero di quote al di sopra
    # del 95% della ricchezza spendibile di vigilia per il peso autorizzato.
    # Sono comprese le posizioni iniziali, escluse le distribuzioni accantonate.
    capitale=cassa+np.bincount(tm,weights=lotti*p['pc'][tm,jm],minlength=n)
    peso=np.where(ids[h]==j[:,None],w[h],0.).sum(1)
    totale=peso*np.minimum(1.,cap[h])*quote[h,0]+(j==bm)*quote[h,1]
    massimale=.95*capitale[t]*totale
    assert np.all((dopo*pc)[compra]<=massimale[compra]+1.e-7)
    prenotazioni=np.bincount(t[compra],weights=1.+1.02*q[compra]*pc[compra]*(1.+costo),minlength=n)
    margine=(cassa-prenotazioni)[prenotazioni>0].min(initial=INIZIALE)
    assert margine>=-1.e-7
    investito=np.bincount(tm,weights=lotti*p['op'][tm,jm],minlength=n)
    stacchi=np.bincount(tm,weights=lotti*p['div'][tm,jm],minlength=n).cumsum()
    ricostruito=(cassa+investito+stacchi)[inizio:]
    err=np.max(abs(ricostruito-v))
    assert err<1.e-7, err
    linee=np.bincount(tm,minlength=n)
    eseguibili=slice(inizio,n-1-ritardo)
    incroci=int((indice_attivo & (quote[:,1]>0))[eseguibili].sum())
    controlli=dict.fromkeys(ATTESE,0)
    if isinstance(eventi,np.ndarray):
        rotazioni(p,ids,w,quote,cap,eventi,tm,jm,lotti,cassa,capitale,t,j,nuovo)
        controlli['eventi']=len(eventi)
    elif eventi is not None:
        allarmi=np.unique(np.r_[t[stop],u[allarme]])
        controlli=differimenti(eventi,p,ids,w,quote,cap,inizio,ritardo,tm,jm,lotti,cassa,capitale,
                                t,j,nuovo,stop,allarmi,v,a)
    return dict(**controlli,saldi=len(v),ordini=len(a),acquisti=int(compra.sum()),stop=int(stop.sum()),
                coda_eseguita=int(urgente.sum()),costi=fee.sum(),cassa_min=residua.min(),
                margine_min=margine,errore_max=err,max_titoli=linee.max(),oltre_due=(linee>2).sum(),
                incroci_piano=incroci,ordini_indice=int((j==bm).sum()),stop_indice=int((stop&(j==bm)).sum()),
                allarmi_J=int(allerta.sum()),aumenti_confermati=aumenti,rientri_confermati=rientri)

def metriche(v,d):
    crescita=v[-1]/v[0]
    anni=(d[-1]-d[0])/np.timedelta64(1,'D')/365.2425
    cagr=100*np.expm1(np.log(crescita)/anni)
    dd=100*np.min(v/np.maximum.accumulate(v)-1)
    r=np.diff(v)/v[:-1]
    return dict(finale=v[-1],totale=(crescita-1)*100,CAGR=cagr,MaxDD=dd,Calmar=-cagr/dd,
                Sortino=r.mean()*np.sqrt(252*len(r))/np.linalg.norm(r[r<0]))

def scrivi(path,records):
    with path.open('w',newline='',encoding='utf-8') as f:
        csvout=csv.DictWriter(f,fieldnames=records[0].keys())
        csvout.writeheader()
        for r in records:
            csvout.writerow({k:f'{x:.12g}' if isinstance(x,float) else x for k,x in r.items()})

def tabella(path,chiave):
    with path.open(encoding='utf-8-sig',newline='') as f:
        records=list(csv.DictReader(f))
    indicizzata={chiave(r):r for r in records}
    assert len(records)==len(indicizzata)
    return indicizzata


def mercato_esteso(radice,src,m):
    with np.load(radice/f'run/{m}_piani.npz') as z:base=dict(z)
    with np.load(src/f'{m}_mercato.npz') as z:p=dict(z)
    d,mesi=calendario(base)
    assert_same(p['days'],base['days'])
    assert_same(p['mo'],mesi)
    ix=base['ix']
    assert int(p['bm'])==ix[int(base['bm'])]
    n,nf=p['op'].shape
    assert n==len(d) and 0<=ix[0]<=ix[-1]<nf
    for k in ('op','lo','pc','ok','conf','med','div','vol','gap'):
        esteso=p[k]
        assert esteso.shape==(base[k].shape[0],nf)
        assert np.array_equal(esteso[:,ix],base[k],equal_nan=True), (m,k)
    for k in ('ud1','uneg','recovery','cooldown_rule'):
        assert np.array_equal(p[k],base[k],equal_nan=True), (m,k)
    if m!='TR':assert not np.any(p['div'])
    p['ix']=np.arange(nf)
    return base,p,d,mesi

def verifica_piano(ids,w,p):
    assert ids.ndim==2 and ids.shape==w.shape and len(w)==len(p['days'])
    assert np.issubdtype(ids.dtype,np.integer) and np.isfinite(w).all()
    assert np.min(w)>=0. and np.max(w.sum(1))<=1.+1.e-10
    attivi=ids[w>0]
    assert len(attivi)>0 and 0<=np.min(attivi)<=np.max(attivi)<len(p['ix'])

def riscontro_H(base,g,ids,w):
    ip=base[g+'_ids']
    wp=base[g+'_w']
    assert_same(w,wp)
    assert_same(ids[w>0],base['ix'][ip[wp>0]])

def tetto(p,base,g,ids,w):
    # La protezione sistemica si basa sui gap della seduta precedente al piano.
    # Il tetto è un limite superiore, le protezioni che durano più giorni possono
    # ridurlo ulteriormente.
    cap=base[g+'_cap'].copy()
    nomi=np.where(w[1:]>0,ids[1:],0)
    osservazioni=p['gap'][np.arange(len(nomi))[:,None],nomi]
    media=(osservazioni*w[1:]).sum(1)
    shock=((p['ud1'][:-1]>=.70)&(media<=-.032))|((p['uneg'][:-1]>=.75)&(media<=-.044))
    acuto=np.r_[False,shock]&base[g+'_shock']
    cap[acuto]=np.minimum(.25,cap[acuto])
    return cap

def prefisso(v,a,refv,refa,primo,inizio,ritardo):
    # Il saldo dell'apertura di prima esecuzione diversa possibile è ancora comune.
    taglio=min(inizio+len(v)-1,primo+ritardo)
    lunghezza=taglio-inizio+1
    assert_same(v[:lunghezza],refv[:lunghezza])
    assert_same(a[a['day']<taglio],refa[refa['day']<taglio])
    return lunghezza

def prefissi_coppie(perimetro,inizio,ritardo):
    # Le quattro regole senza g devono avere cassa, saldi, proposte e
    # ordini identici finché le decisioni non producono una biforcazione.
    # B e E differiscono solo per l'ulteriore condizione di astensione.
    for i,prima in enumerate('BELV'):
        for seconda in 'BELV'[i+1:]:
            a,v,o=perimetro[prima]
            b,w,q=perimetro[seconda]
            n=min(len(a),len(b))
            cambi=np.flatnonzero(a[:n,9]!=b[:n,9])
            if len(cambi):
                j=cambi[0]
                assert_same(a[:j+1,:9],b[:j+1,:9])
                primo=int(a[j,0])
                if prima=='B' and seconda=='E':
                    assert a[j,9]>0 and b[j,9]==0
            else:
                assert_same(a,b)
                primo=len(v)+inizio
            prefisso(v,o,w,q,primo,inizio,ritardo)

def confronta(r,v,d,mesi,b,riep):
    for k in ('ordini','stop','oltre_due'):
        assert int(r[k])==riep[k]
    assert abs(float(r['costi'])-riep['costi'])<1.e-6
    met=metriche(v,d[mesi[b]:])
    for nome,i,end in [('inizio',0,36),('nel2023',36,48),('fino2023',0,48),
                       ('dal2024',48,82),('fino2025',0,72),('nel2026',72,82)]:
        if end<=b:continue
        primo=mesi[max(b,i)]
        ultimo=mesi[end]
        m=metriche(v[primo-mesi[b]:ultimo-mesi[b]+1], d[primo:ultimo+1])
        met[nome]=m['totale'] if nome.startswith('nel') else m['CAGR']
        met['DD_'+nome]=m['MaxDD']
    for k,x in met.items():
        assert abs(float(r[k])-x)<1.e-6, (r['chiave'],k,float(r[k]),x)


F20='BELVP'
CONTROLLI='Zg'
ATTESE=('eventi','rinvii','giorni_previsti','giorni_attesi','abbreviati','stop_in_attesa','saldi_comuni')
CAMPI=('saldi','ordini','acquisti','stop','coda_eseguita','allarmi_J','aumenti_confermati',
       'rientri_confermati','oltre_due','incroci_piano','ordini_indice','stop_indice')+ATTESE
def riepilogo(blocco):
    return dict(conti=len(blocco),**{k:int(sum(x[k] for x in blocco)) for k in CAMPI},
                cassa_min=min(x['cassa_min'] for x in blocco),
                margine_min=min(x['margine_min'] for x in blocco),
                errore_max=max(x['errore_max'] for x in blocco),
                max_titoli=max(x['max_titoli'] for x in blocco),errori=0)

def trasmissione(p,base,g,Z,G):
    z,w,q=Z
    verifica_piano(z,w,p)
    assert z.shape==w.shape==q.shape==(len(p['days']),2)
    assert_same(w,base[g+'_w'])
    hz=np.r_[base['ix'],len(p['ix']),len(p['ix'])+1][base[g+'_ids']]
    riscontro_H(base,g,hz,w)
    assert_same(z[:,0],hz[:,0])
    assert np.isin(q,np.arange(5)/4).all() and (q.sum(1)<=1.).all()
    for x,y in zip(Z,G):assert_same(x,y)

def misura(v,a,d,mo,forti):
    # Nuovi massimi inclusi i pareggi. L'ultimo giorno chiude la pausa eventualmente aperta.
    picchi=np.where(v==np.maximum.accumulate(v))[0]
    lunghezza=np.diff(np.r_[d[picchi],d[-1]]).astype(int).max()
    tempo=np.arange(1,mo[48]+1)
    stallo=(tempo-picchi[np.searchsorted(picchi,tempo,'right')-1]>=63).sum()
    c=np.cumsum(np.r_[0.,a['fee']])
    costi=100*np.diff(c[np.searchsorted(a['day'],mo)])/v[mo[:-1]]
    ricavo=v[mo[1:]]/v[mo[:-1]]
    periodo=np.arange(82)
    ord44=(periodo<47)&~forti
    ord22=ord44&(periodo>=24)
    def composto(z):return 100*(np.prod(ricavo[z])-1)
    x=metriche(v,d)
    return dict(n22=ord22.sum(),n44=ord44.sum(),n_forti=forti.sum(),ord22=composto(ord22),
        ord47=composto(ord44),forti=composto(forti),sopra10=(ricavo[forti]>=1.1-1.e-12).sum(),
        CAGR=x['CAGR'],MaxDD=x['MaxDD'],stall_pre=stallo,pausa_giorni=lunghezza,
        costo22=costi[ord22].sum(),costo82=costi.sum())
def griglia(a,z):
    return tuple(int(a[k]>z[k]+1.e-8) for k in ('ord22','ord47'))+tuple(
        int(a[k]>=z[k]-1.e-8) for k in ('forti','sopra10','CAGR','MaxDD'))+tuple(
        int(a[k]<=z[k]) for k in ('stall_pre','pausa_giorni'))+tuple(
        int(a[k]<z[k]-1.e-8) for k in ('costo22','costo82'))

def verifica(radice,s8,s13,s17,s20,dest,m):
    base,p,d,mo=mercato_esteso(radice,s8,m)
    regole=CONTROLLI+('' if s20.name=='solo-controlli' else F20)
    tabelle=[];valori=[];riepiloghi=[];elenco=[]
    with ExitStack() as st:
        def apri(f,tip):return st.enter_context(np.load(f/f'{m}_{tip}.npz'))
        fonti={};stats={}
        for src,varianti in [(s13,'Z'),(s17,'g')]+([(s20,F20)] if 'P' in regole else []):
            nav,ordini=apri(src,'nav'),apri(src,'ordini')
            ar=(nav,ordini)
            assert_same(nav['days'],p['days'])
            assert set(nav.files)-{'days'}==set(ordini.files)
            if src==s20:
                azioni,attese=apri(src,'azioni'),apri(src,'attese')
                chiavi={x for x in ordini.files if x.split('_')[-1] in F20}
                assert len(chiavi)==128*len(F20)
                assert set(azioni.files)-{'days'}==set(attese.files)-{'days'}==chiavi
                esterne=set(ordini.files)-chiavi
                assert len(esterne)==256 and all(x.split('_')[-1] in CONTROLLI for x in esterne)
                for x in esterne:
                    rifv,rifa=fonti[x.split('_')[-1]]
                    assert_same(nav[x],rifv[x])
                    assert_same(ordini[x],rifa[x])
            for k in varianti:fonti[k]=ar
            s=tabella(src/f'{m}_esiti.csv',lambda r:r['chiave'])
            assert set(s)==set(ordini.files)
            if src==s20:duplicati={x:s[x] for x in esterne}
            stats.update({kk:y for kk,y in s.items() if y['regola'] in varianti})
        piano_z,piano_g=apri(s13,'piani'),apri(s17,'piani')
        origine=apri(radice/'run','rischionav')
        assert_same(origine['days'],p['days'])
        for g in GRUPPI:
            with np.load(radice/f'work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            assert dist.shape[0]==len(d) and dist.shape[1]>=len(p['ix'])
            Z=tuple(piano_z[g+'_Z_'+tag] for tag in ('ids','w','q'))
            G=tuple(piano_g[g+'_g_'+tag] for tag in ('ids','w','q'))
            trasmissione(p,base,g,Z,G)
            lim=tetto(p,base,g,*Z[:2])
            h=origine[f'lungo_{g}_c1_H_EJ'][mo]
            forti=h[1:]/h[:-1]>=1.1
            if m=='TR' and g=='FULL':assert forti.sum()==13 and forti[:47].sum()==3 and forti[24:47].sum()==1
            interni={}
            if 'P' in regole:
                for lag in '12':
                    nomefile=f'{m}_{g}_c{lag}_fit.npz'
                    with np.load(s20/nomefile) as f:interni[lag]=f['z']
                    with np.load(Path('sim19')/nomefile) as f:assert_same(interni[lag],f['z'])
            for b in ([0,48] if g=='FULL' else [0]):
                nome='lungo' if b==0 else 'breve'
                inizio=mo[b]
                for sc in SCENARI:
                    comuni={};misure={};coppie={}
                    for k in regole:
                        chiave=f'{nome}_{g}_{sc}_{k}'
                        nav,ordini=fonti[k]
                        v,a=nav[chiave],ordini[chiave]
                        try:
                            eventi=None
                            if k in CONTROLLI:
                                comuni[k]=(v,a)
                                if k=='Z' and interni and sc[0]=='c' and not b:eventi=interni[sc[1]]
                            else:
                                ref='g' if k=='P' else 'Z'
                                az,at=azioni[chiave],attese[chiave]
                                requisiti(p,az,at,interni[sc[1]],k,sc,inizio)
                                eventi=(k,az,at,*comuni[ref])
                                if k!='P':coppie[k]=az,v,a
                            s=conto(p,sc,inizio,*Z,base[g+'_br'],lim,dist,v,a,eventi)
                            r=stats[chiave]
                            assert (r['area'],r['gruppo'],r['periodo'],r['scenario'],r['regola'])==(m,g,nome,sc,k)
                            confronta(r,v,d,mo,b,s)
                            if 'P' in regole and chiave in duplicati:
                                z=duplicati[chiave]
                                assert (z['area'],z['gruppo'],z['periodo'],z['scenario'],z['regola'])==(m,g,nome,sc,k)
                                confronta(z,v,d,mo,b,s)
                            s['regola']=k
                            s['riscontro_esiti']=int(chiave in stats)
                            elenco.append(s)
                            if b==0:misure[k]=misura(v,a,d,mo,forti)
                        except Exception:
                            print('Anomalia',m,chiave,flush=True)
                            raise
                    if 'P' in regole:prefissi_coppie(coppie,inizio,int(sc[1]))
                    if not b:
                        for k in regole:
                            cifre={f'criteri_{c}':sum(griglia(misure[k],misure[c])) for c in CONTROLLI}
                            if g=='FULL':
                                valori.append(dict(area=m,scenario=sc,regola=k,**misure[k],**cifre))
                            else:tabelle.append(dict(scenario=sc,regola=k,**cifre))
        assert len(elenco)==128*len(regole)
        assert len(valori)==4*len(regole) and len(tabelle)==120*len(regole)
    for k in regole:
        blocco=[x for x in elenco if x['regola']==k]
        assert len(blocco)==128
        riepiloghi.append(dict(area=m,regola=k,esiti_csv=sum(x['riscontro_esiti'] for x in blocco),**riepilogo(blocco)))
    for row in valori:
        y=[x for x in tabelle if x['scenario']==row['scenario'] and x['regola']==row['regola']]
        assert len(y)==30
        for c in CONTROLLI:row[f'tutti30_{c}']=sum(x[f'criteri_{c}']==10 for x in y)
    print(m,riepilogo(elenco),flush=True)
    return riepiloghi,valori

if __name__=='__main__':
    base,fonte8,fonte13,fonte17,fonte20,uscita=map(Path,sys.argv[1:7])
    uscita.mkdir(exist_ok=True,parents=True)
    aree=sys.argv[7:] or ['TR','USA','EU']
    assert len(set(aree))==len(aree) and set(aree)<=set(('TR','USA','EU'))
    aggregati=[];metriche_composte=[]
    for area in aree:
        conti,quadro=verifica(base,fonte8,fonte13,fonte17,fonte20,uscita,area)
        aggregati.extend(conti);metriche_composte.extend(quadro)
    scrivi(uscita/'totali.csv',aggregati)
    scrivi(uscita/'misure.csv',metriche_composte)
