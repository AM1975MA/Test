"""Verifica di F07 con sole serie e operazioni archiviate, senza chiamare il simulatore.
Uso: python verifica.py RADICE_F06 ESITI_F07 CARTELLA_CSV [TR USA EU]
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
RAMI='HIFRPMTNLVDCABQS'
SCELTA='HFRPMT'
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

def booleano(x):
    assert x in ('True','False','0','1','0.0','1.0'), x
    return x in ('True','1','1.0')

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

def decisioni(g,nav,registre,d,mesi,p):
    # Le finestre sono ritagliate prima di calcolare i voti e la selezione.
    storico={k:nav[f'lungo_{g}_c1_{k}'] for k in SCELTA+'I'}
    esito={k:[] for k in RAMI}
    scelte=[]
    voti=0
    copertura={k:0 for l in (42,63,84) for k in (f'mercato{l}_valido',f'confronto{l}_valido')}
    for t,primo in enumerate(mesi[:-1]):
        r=registre[g,t]
        a=max(0,primo-1)
        assert str(d[primo])==r['mese'][:10]
        if t>=3:
            assert d[a]<d[primo] and str(d[a])==r['taglio'][:10]
        else:
            assert not r['taglio']
        finestre=[max(0,mesi[t-h]-1) for h in (3,6,12) if t>=h]
        voti+=len(finestre)
        if finestre:
            h,i=storico['H'][:primo],storico['I'][:primo]
            forte=sum(h[-1]*i[b]>i[-1]*h[b] for b in finestre)>len(finestre)/2
            positivo=sum(i[-1]>i[b] for b in finestre)>len(finestre)/2
        else:
            forte=positivo=True
        assert forte==booleano(r['forte']) and positivo==booleano(r['positivo']), (g,t,'voti')
        scelta='H'
        if t>=12:
            b=max(0,mesi[max(0,t-24)]-1)
            utilita={}
            for k in SCELTA:
                v=storico[k][b:primo]
                # Uso la profondità moltiplicativa in luogo della serie in log.
                quota_min=np.min(v/np.maximum.accumulate(v))
                utilita[k]=np.log((v[-1]/v[0])*quota_min)
                assert abs(float(r['score_'+k])-utilita[k])<1.e-10
            scelta=next(k for k in SCELTA if max(utilita.values())-utilita[k]<=1e-12)
        assert scelta==r['scelta'], (g,t,'N',scelta,r['scelta'])
        scelte.append(scelta)
        quote={'H':(1.,0.),'I':(0.,1.),'F':(.5,.5)}
        quote['R']=quote['H' if forte else 'I']
        quote['P']=quote['H' if forte else 'F']
        quote['M']=quote['H'] if forte else (.5,.5 if positivo else 0.)
        quote['T']=quote['H'] if positivo else (.5,0.)
        quote['N']=quote[scelta]
        for periodo,regola in ((42,'B'),(63,'L'),(84,'Q')):
            mercato,vantaggio=indicatori(p,g,primo,periodo)
            nome='vantaggio' if periodo==63 else f'vantaggio{periodo}'
            for campo,x in [(f'mercato{periodo}',mercato),(nome,vantaggio)]:
                if x is None:
                    assert not r[campo], (g,t,campo)
                else:
                    assert abs(float(r[campo])-x)<1.e-10, (g,t,campo,x,r[campo])
            copertura[f'mercato{periodo}_valido']+=int(mercato is not None)
            copertura[f'confronto{periodo}_valido']+=int(vantaggio is not None)
            indice_positivo=mercato is not None and mercato>0.
            sposta=indice_positivo and vantaggio is not None and vantaggio<=1.e-12
            quote[regola]=quote['F'] if sposta else quote['H']
            if periodo==63:
                quote['D']=quote['I'] if sposta else quote['H']
                quote['V']=(.5,0.) if mercato is not None and mercato<=0. else quote['H']
                quote['C']=quote['L'] if indice_positivo else quote['V']
                quote['A']=quote['F'] if sposta and vantaggio<-.0072 else quote['H']
                quote['S']=quote['H'] if forte else quote['L']
        for k in RAMI:
            assert (float(r['H_'+k]),float(r['I_'+k]))==quote[k]
            esito[k].append(quote[k])
    dati={k:np.repeat(v,np.diff(mesi),axis=0) for k,v in esito.items()}
    for v in dati.values():
        assert v.shape==(len(d)-1,2) and (v>=0).all() and (v.sum(1)<=1.).all()
    return dati, dict(gruppo=g,mesi=len(scelte),finestre=voti,selezioni_N=len(scelte)-12,
                     **{'N_'+k:scelte[12:].count(k) for k in SCELTA},
                     mesi_M_H=esito['M'].count((1.,0.)),mesi_M_F=esito['M'].count((.5,.5)),
                     mesi_M_cassa=esito['M'].count((.5,0.)),**copertura,
                     mesi_L_F=esito['L'].count((.5,.5)),
                     mesi_D_I=esito['D'].count((0.,1.)),mesi_V_cassa=esito['V'].count((.5,0.)),
                     mesi_C_F=esito['C'].count((.5,.5)),mesi_C_cassa=esito['C'].count((.5,0.)),
                     mesi_A_F=esito['A'].count((.5,.5)),
                     **{'mesi_'+k+'_F':esito[k].count((.5,.5)) for k in 'BQS'},errori=0)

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

def conto(p,g,sc,inizio,quote,dist,v,a):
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
    ammesso=((p[g+'_ids'][h]==j[:,None])&(p[g+'_w'][h]>0)).any(1)
    attivo=ammesso & (quote[h,0]>0)
    passivo=(j==int(p['bm'])) & (quote[h,1]>0)
    assert np.all((attivo|passivo)[compra])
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
    distanza=np.where(p[g+'_br'][h[stop]],dist[h[stop],mondo[stop]],.055)
    barriera=ref*(1.-distanza)
    minimo=p['lo'][t[stop],j[stop]]
    assert np.all((op[stop]<=barriera)|((minimo>0)&(minimo<=barriera)))
    assert np.allclose(px[stop],np.minimum(op[stop],barriera)*(1.-scarto),atol=1.e-9,rtol=0.)
    assert np.all((dopo[stop]==0)|(richieste[indice[stop]]==capienza[stop]))
    # Rientro successivo a uno stop con eseguito. La conferma è datata u+2,
    # quindi deve essere nota prima della data del piano di riacquisto.
    chiedi=np.sort(j[compra]*n+t[compra])
    pos=np.searchsorted(chiedi,j[stop]*n+t[stop],side='right')
    seguente=np.r_[chiedi,n*(len(p['ix'])+1)][pos]-j[stop]*n
    grezzo=np.minimum(op[stop],barriera)
    profondo=grezzo<=.92*ref
    scadenza=t[stop]+np.where(profondo,7,4)
    for i in np.flatnonzero(seguente<scadenza):
        allarme=t[stop][i]
        dopo_allarme=max(allarme+(4 if profondo[i] else 2),allarme+ritardo+2,ritardo+3)
        piano=seguente[i]-ritardo
        assert piano>allarme and seguente[i]>=dopo_allarme
        soglia=(grezzo[i]+ref[i])/2
        assert (p['conf'][dopo_allarme-ritardo-3:piano-2,j[stop][i]]>=soglia).any()
    urgente=(~stop)&(~compra)&(px!=op)
    assert np.allclose(px[urgente],op[urgente]*(1.-scarto),atol=1.e-9,rtol=0.)
    # Un allarme con quantità residue a fine giornata deve avere consumato il
    # volume disponibile e va collegato alla prima cessione successiva.
    # L'indice è escluso da questo controllo nei giorni in cui è protetto.
    u=tm-1
    piano=u-ritardo
    chiave=u*len(p['ix'])+jm
    apertura=np.isin(chiave,codice[nuovo])
    base=np.where(apertura,p['op'][u,jm],p['pc'][u,jm])
    soglia=base*(1.-np.where(p[g+'_br'][piano],dist[piano,p['ix'][jm]],.055))
    low=p['lo'][u,jm]
    toccato=p['ok'][u,jm]&((p['op'][u,jm]<=soglia)|((low>0)&(low<=soglia)))
    in_H=((p[g+'_ids'][piano]==jm[:,None])&(p[g+'_w'][piano]>0)).any(1)&(quote[piano,0]>0)
    protetto=(jm==int(p['bm']))&(quote[piano,1]>0)&(~in_H)
    allarme=toccato&(~protetto)
    consumo=np.zeros(len(u))
    z=np.searchsorted(blocchi,chiave)
    noti=(z<len(blocchi)) & (blocchi[np.minimum(z,len(blocchi)-1)]==chiave)
    consumo[noti]=richieste[z[noti]]
    limite=np.floor(parte*np.fmin(np.nan_to_num(p['med'][u,jm]),np.nan_to_num(p['vol'][u,jm])))
    assert (consumo[allarme]>=limite[allarme]).all()
    # La coda prosegue dopo un eseguito parziale anche se non scatta un altro stop.
    con_residuo=urgente & (dopo>0)
    candidati=np.r_[jm[allarme]*n+u[allarme], j[con_residuo]*n+t[con_residuo]]
    calendario_ordini=np.sort(j*n+t)
    seg=np.searchsorted(calendario_ordini,candidati,side='right')
    prossimo=np.r_[calendario_ordini,-1][seg]
    stesso=prossimo//n==candidati//n
    assert_same(np.unique(prossimo[stesso]),np.sort(j[urgente]*n+t[urgente]))
    # Contabilità per eventi, senza riciclare il ricavato della stessa seduta negli acquisti.
    residua=INIZIALE-np.cumsum(q*px+fee)
    assert residua.min()>=-1.e-7
    cassa=np.r_[INIZIALE,residua][np.searchsorted(t,np.arange(n),side='left')]
    prenotazioni=np.bincount(t[compra],weights=1.+1.02*q[compra]*pc[compra]*(1.+costo),minlength=n)
    margine=(cassa-prenotazioni)[prenotazioni>0].min(initial=INIZIALE)
    assert margine>=-1.e-7
    investito=np.bincount(tm,weights=lotti*p['op'][tm,jm],minlength=n)
    stacchi=np.bincount(tm,weights=lotti*p['div'][tm,jm],minlength=n).cumsum()
    ricostruito=(cassa+investito+stacchi)[inizio:]
    err=np.max(abs(ricostruito-v))
    assert err<1.e-7, err
    # In assenza di uscite dell'indice per stop o di blocchi residui,
    # il numero di giorni in cui il riferimento è richiesto in entrambi i ruoli
    # discende interamente dai pesi attivi del piano e dalle scelte di inizio mese.
    bm=int(p['bm'])
    assert not np.any((stop|urgente)&(j==bm))
    assert not np.any(allarme&(jm==bm))
    piani=np.arange(inizio,n-1-ritardo)
    nel_piano=((p[g+'_ids'][piani]==bm)&(p[g+'_w'][piani]>0)).any(1)
    assert np.min(p[g+'_cap'][piani])>0.
    incroci=(nel_piano&(quote[piani,0]>0)&(quote[piani,1]>0)).sum()
    linee=np.bincount(tm,minlength=n)
    return dict(saldi=len(v),ordini=len(a),acquisti=int(compra.sum()),stop=int(stop.sum()),
                coda_eseguita=int(urgente.sum()),stop_indice=int((stop&(j==int(p['bm']))).sum()),costi=fee.sum(),cassa_min=residua.min(),
                margine_min=margine,errore_max=err,max_titoli=linee.max(),incroci=incroci,oltre_due=(linee>2).sum())

def metriche(v,d):
    crescita=v[-1]/v[0]
    anni=(d[-1]-d[0])/np.timedelta64(1,'D')/365.2425
    cagr=100*np.expm1(np.log(crescita)/anni)
    dd=100*np.min(v/np.maximum.accumulate(v)-1)
    r=np.diff(v)/v[:-1]
    return dict(finale=v[-1],totale=(crescita-1)*100,CAGR=cagr,MaxDD=dd,Calmar=-cagr/dd,
                Sortino=r.mean()*np.sqrt(252*len(r))/np.linalg.norm(r[r<0]))

def confronta(r,v,d,mesi,b,q,riep):
    for k in ('ordini','stop','oltre_due','incroci'):
        assert int(r[k])==riep[k]
    assert abs(float(r['costi'])-riep['costi'])<1.e-6
    met=metriche(v,d[mesi[b]:])
    qm=q[mesi[b:-1]]
    met.update(pesi_attivi=100*qm[:,0].mean(),pesi_indice=100*qm[:,1].mean(),
               cambi=np.any(qm[1:]!=qm[:-1],axis=1).sum())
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

def totale(serie):
    def somma(k):
        return sum(x[k] for x in serie)
    return dict(conti=len(serie),**{k:somma(k) for k in ('saldi','ordini','acquisti','stop','coda_eseguita','stop_indice','incroci')},
                **{k:min(x[k] for x in serie) for k in ('cassa_min','margine_min')},
                **{k:max(x[k] for x in serie) for k in ('errore_max','max_titoli')},errori=0)

def mercato(radice,src,dest,m):
    assert m in ('TR','USA','EU')
    with np.load(radice/f'run/{m}_piani.npz') as z:p=dict(z)
    d,mesi=calendario(p)
    dec=tabella(src/f'{m}_decisioni.csv',lambda r:(r['gruppo'],int(r['t'])))
    stats=tabella(src/f'{m}_esiti.csv',lambda r:r['chiave'])
    assert len(dec)==31*82 and len(stats)==2048
    righe=[]
    registri=[]
    riepiloghi=[]
    with (np.load(src/f'{m}_nav.npz') as nav,np.load(src/f'{m}_ordini.npz') as ordini,
          np.load(radice/f'run/{m}_rischionav.npz') as refnav,np.load(radice/f'run/{m}_rischioordini.npz') as reford):
        assert_same(nav['days'],p['days'])
        assert_same(refnav['days'],p['days'])
        assert set(ordini.files)==set(stats)==set(nav.files)-{'days'}
        for g in GRUPPI:
            quote,controlli=decisioni(g,nav,dec,d,mesi,p)
            registri.append(dict(area=m,**controlli))
            with np.load(radice/f'work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            for b in ([0,48] if g=='FULL' else [0]):
                nome='lungo' if b==0 else 'breve'
                for sc in SCENARI:
                    blocco=[]
                    for k in RAMI:
                        chiave=f'{nome}_{g}_{sc}_{k}'
                        r=stats[chiave]
                        assert (r['area'],r['gruppo'],r['scenario'],r['periodo'],r['regola'])==(m,g,sc,nome,k)
                        v,a=nav[chiave],ordini[chiave]
                        if k=='H':
                            assert_same(refnav[chiave+'_EJ'],v)
                            assert_same(reford[chiave+'_EJ'],a)
                            basev,basea=v,a
                        if k=='I':
                            assert (a['id']==p['ix'][int(p['bm'])]).all() and (a['qty']>0).all()
                            if g!='FULL':
                                assert_same(nav[f'lungo_FULL_{sc}_I'],v)
                                assert_same(ordini[f'lungo_FULL_{sc}_I'],a)
                        if k in 'RPMTNLVDCABQS':
                            # Stessa curva fino all'apertura del primo possibile cambio, inclusa.
                            primo=np.flatnonzero(quote[k][mesi[b]:,0]!=1.)
                            taglio=min(len(d)-1,mesi[b]+primo[0]+int(sc[1])) if len(primo) else len(d)-1
                            fine=taglio-mesi[b]+1
                            assert_same(v[:fine],basev[:fine])
                            assert_same(a[a['day']<taglio],basea[basea['day']<taglio])
                        try:
                            s=conto(p,g,sc,mesi[b],quote[k],dist,v,a)
                            confronta(r,v,d,mesi,b,quote[k],s)
                        except Exception:
                            print('Anomalia',m,chiave,flush=True)
                            raise
                        blocco.append(s)
                    righe.extend(blocco)
                    riepiloghi.append(dict(area=m,periodo=nome,gruppo=g,scenario=sc,**totale(blocco)))
    assert len(righe)==2048
    dest.mkdir(parents=True,exist_ok=True)
    scrivi(dest/f'conti_{m}.csv',riepiloghi)
    scrivi(dest/f'decisioni_{m}.csv',registri)
    print(m,totale(righe),flush=True)

def riepilogo(dest):
    righe=[]
    for m in ['TR','USA','EU']:
        c=list(tabella(dest/f'conti_{m}.csv',lambda r:(r['gruppo'],r['periodo'],r['scenario'])).values())
        v=list(tabella(dest/f'decisioni_{m}.csv',lambda r:r['gruppo']).values())
        assert len(c)==128 and len(v)==31
        assert all(r['area']==m and int(r['errori'])==0 for r in c+v)
        a={k:sum(int(r[k]) for r in c) for k in ('conti','saldi','ordini','acquisti','stop','coda_eseguita','stop_indice','incroci')}
        b={k:sum(int(r[k]) for r in v) for k in ('mesi','finestre','selezioni_N','mercato42_valido','confronto42_valido','mercato63_valido','confronto63_valido','mercato84_valido','confronto84_valido')}
        assert a['conti']==2048 and b['mesi']==31*82 and b['selezioni_N']==31*70
        righe.append(dict(area=m,**a,**b,errori=0))
    somma={k:sum(r[k] for r in righe) for k in righe[0] if k!='area'}
    scrivi(dest/'totali.csv',righe+[dict(area='Totale',**somma)])
    print(somma,flush=True)

if __name__=='__main__':
    base,fonte,uscita=map(Path,sys.argv[1:4])
    aree=sys.argv[4:] or ['TR','USA','EU']
    for area in aree:
        mercato(base,fonte,uscita,area)
    if set(aree)=={'TR','USA','EU'}:
        riepilogo(uscita)
