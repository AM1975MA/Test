"""Verifica di F09B con sole serie e operazioni archiviate, senza chiamare il simulatore.
Uso: python3 verifica_b.py RADICE_F06 sim8 sim9b CARTELLA_CSV sim3 sim9 [TR USA EU]
La radice F06 contiene run/ e work/. Vedere README per gli input.
"""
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

def conto(p,sc,inizio,ids,w,quote,br,cap,dist,v,a):
    n=len(p['days'])
    ritardo=int(sc[1])
    costo,scarto,parte=(.0015,.001,.1) if sc[0]=='c' else (.003,.005,.01)
    assert v.shape==(n-inizio,) and v[0]==INIZIALE and (v>0).all() and np.isfinite(v).all()
    assert len(a)>0
    t=a['day'].astype(int)
    mondo=a['id'].astype(int)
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
    return dict(saldi=len(v),ordini=len(a),acquisti=int(compra.sum()),stop=int(stop.sum()),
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


REGOLE=('T','W')
CAMPI=('saldi','ordini','acquisti','stop','coda_eseguita','allarmi_J','aumenti_confermati',
       'rientri_confermati','ordini_fuori_pannello_F06','saldi_comuni_H','oltre_due',
       'incroci_piano','ordini_indice','stop_indice')
def riepilogo(blocco):
    return dict(conti=len(blocco),**{k:int(sum(x[k] for x in blocco)) for k in CAMPI},
                cassa_min=min(x['cassa_min'] for x in blocco),
                margine_min=min(x['margine_min'] for x in blocco),
                errore_max=max(x['errore_max'] for x in blocco),
                max_titoli=max(x['max_titoli'] for x in blocco),errori=0)

def indicatori(p,g,primo,periodo):
    # Un'apertura in più degli intervalli. I dividendi alla prima apertura non spettano
    # a chi entra quel giorno. La serie si ferma prima della data del piano.
    if primo<periodo+1:return None,None
    def rendimento(j):
        a=p['op'][primo-periodo-1:primo,j]
        ok=p['ok'][primo-periodo-1:primo,j]
        if not (ok[0] and ok[-1]):return None
        div=p['div'][primo-periodo:primo,j]
        assert a.size==periodo+1 and div.size==periodo and a[0]>0 and a[-1]>0
        return float((a[-1]-a[0]+sum(div))/a[0])
    mercato=rendimento(int(p['bm']))
    if mercato is None:return None,None
    nomi=p[g+'_ids'][primo]
    pesi=p[g+'_w'][primo]
    assert np.min(pesi)>=0 and sum(pesi)<=1.+1.e-10
    if sum(pesi)==0:return mercato,None
    vantaggio=0.
    for j,w in zip(nomi,pesi):
        if w==0:continue
        v=rendimento(j)
        if v is None:return mercato,None
        vantaggio+=w*(v-mercato)
    return mercato,vantaggio/sum(pesi)

def coincide(a,b):
    # Le colonne a peso nullo non danno luogo a ordini.
    i,w,q=a
    j,u,r=b
    return ((w==u)&((w==0)|(i==j))&(q==r)).all(1)

def verifica_filtro(base,p,mesi,g,h,indice,z,voci,decisioni):
    n=len(p['days'])
    idsH=np.r_[base['ix'],len(p['ix']),len(p['ix'])+1][base[g+'_ids']]
    wH=base[g+'_w']
    qH=np.tile([1.,0.],(n,1))
    H=idsH,wH,qH
    F=idsH,wH,np.full((n,2),.5)
    assert h.shape==indice.shape==(n,) and min(indice)>0.
    rapporto=h/indice
    assert np.isfinite(rapporto).all()
    for ids,w,q in voci.values():
        verifica_piano(ids,w,p)
        assert ids.shape==w.shape==q.shape==(n,2)
        assert np.isfinite(q).all() and (q>=0).all() and (q.sum(1)<=1.).all()
        assert (q[:,1]<=.5).all()
        assert_same(wH,w)
    scatta=congiunto=0
    cambia_T=cambia_W=0
    for t,(a,b) in enumerate(zip(mesi[:-1],mesi[1:])):
        eta=int(np.argmax(h[:a][::-1])) if a else 0
        eta_rel=int(np.argmax(rapporto[:a][::-1])) if a else 0
        mk,_=indicatori(base,g,a,63)
        relativo=eta_rel>=63
        doppio=relativo and eta>=63 and mk is not None and mk>0.
        r=decisioni[g,t]
        assert r['giorno']==str(p['days'][a])[:10]
        assert int(r['eta_relativa'])==eta_rel
        def flag(x):
            assert x in ('0','1','False','True')
            return x in ('1','True')
        assert flag(r['stallo_relativo'])==relativo and flag(r['doppio'])==doppio
        T=z if relativo else H
        W=F if doppio else T
        intervallo=slice(a,b)
        assert coincide(voci['T'],T)[intervallo].all(),(g,t,'T')
        assert coincide(voci['W'],W)[intervallo].all(),(g,t,'W')
        scatta+=int(relativo)
        congiunto+=int(doppio)
        cambia_T+=int(not coincide(T,z)[intervallo].all())
        cambia_W+=int(not coincide(W,T)[intervallo].all())
    riga=dict(gruppo=g,mesi=len(mesi)-1,mesi_stallo_relativo=scatta,mesi_doppio=congiunto,
              mesi_T_diverso_Z=cambia_T,mesi_W_diverso_T=cambia_W,errori=0)
    return H,riga

def verifica(radice,src8,src,dest,src7,src9,m):
    assert m in ('TR','USA','EU')
    base,p,d,mesi=mercato_esteso(radice,src8,m)
    n=len(d)
    stats=tabella(src/f'{m}_esiti.csv',lambda r:r['chiave'])
    decisioni=tabella(src/f'{m}_decisioni.csv',lambda r:(r['gruppo'],int(r['t'])))
    assert len(decisioni)==31*82
    assert len(stats)==32*len(SCENARI)*len(REGOLE)
    dettagli=[]
    controlli=[]
    trasmissione=[]
    with (np.load(src/f'{m}_piani.npz') as pianificati,np.load(src/f'{m}_nav.npz') as nav,
          np.load(src/f'{m}_ordini.npz') as ordini,np.load(src7/f'{m}_nav.npz') as mercato7,np.load(src9/f'{m}_piani.npz') as piani9,
          np.load(radice/f'run/{m}_rischionav.npz') as refnav,np.load(radice/f'run/{m}_rischioordini.npz') as reford):
        assert_same(nav['days'],p['days'])
        assert_same(mercato7['days'],p['days'])
        assert_same(refnav['days'],p['days'])
        assert set(ordini.files)==set(stats)==set(nav.files)-{'days'}
        for g in GRUPPI:
            with np.load(radice/f'work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            assert dist.shape[0]==n and dist.shape[1]>=len(p['ix'])
            br=base[g+'_br']
            piani={}
            voci={k:tuple(pianificati[g+'_'+k+'_'+tag] for tag in ('ids','w','q')) for k in REGOLE}
            z=tuple(piani9[g+'_Z_'+tag] for tag in ('ids','w','q'))
            h=mercato7[f'lungo_{g}_c1_H']
            assert_same(h,refnav[f'lungo_{g}_c1_H_EJ'])
            indice=mercato7[f'lungo_{g}_c1_I']
            H,riga=verifica_filtro(base,p,mesi,g,h,indice,z,voci,decisioni)
            trasmissione.append(dict(area=m,**riga))
            for k,(ids,w,q) in voci.items():
                cambia=~coincide(voci[k],H)
                piani[k]=(ids,w,q,cambia,tetto(p,base,g,ids,w))
            for b in ([0,48] if g=='FULL' else [0]):
                nome='lungo' if b==0 else 'breve'
                inizio=mesi[b]
                for sc in SCENARI:
                    blocco=[]
                    rif=f'{nome}_{g}_{sc}_H_EJ'
                    refv,refa=refnav[rif],reford[rif]
                    for k in REGOLE:
                        chiave=f'{nome}_{g}_{sc}_{k}'
                        r=stats[chiave]
                        assert (r['area'],r['gruppo'],r['scenario'],r['periodo'],r['regola'])==(m,g,sc,nome,k)
                        v,a=nav[chiave],ordini[chiave]
                        ids,w,q,cambia,cap=piani[k]
                        try:
                            primo=inizio+int(np.flatnonzero(np.r_[cambia[inizio:],True])[0])
                            comuni=prefisso(v,a,refv,refa,primo,inizio,int(sc[1]))
                            s=conto(p,sc,inizio,ids,w,q,br,cap,dist,v,a)
                            confronta(r,v,d,mesi,b,s)
                            s['ordini_fuori_pannello_F06']=int((~np.isin(a['id'],base['ix'])).sum())
                            s['saldi_comuni_H']=comuni
                        except Exception:
                            print('Anomalia',m,chiave,flush=True)
                            raise
                        blocco.append(s)
                    dettagli.extend(blocco)
                    controlli.append(dict(area=m,periodo=nome,gruppo=g,scenario=sc,**riepilogo(blocco)))
    assert len(dettagli)==len(stats) and len(controlli)==128
    dest.mkdir(parents=True,exist_ok=True)
    scrivi(dest/f'conti_b_{m}.csv',controlli)
    scrivi(dest/f'piani_b_{m}.csv',trasmissione)
    res=dict(area=m,**riepilogo(dettagli))
    print(res,flush=True)
    return res

if __name__=='__main__':
    base,fonte8,fonte,uscita,fonte7,fonte9=map(Path,sys.argv[1:7])
    aree=sys.argv[7:] or ['TR','USA','EU']
    aggregati=[verifica(base,fonte8,fonte,uscita,fonte7,fonte9,area) for area in aree]
    if len(aree)==3 and set(aree)=={'TR','USA','EU'}:
        scrivi(uscita/'totali_b.csv',aggregati)
