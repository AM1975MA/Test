"""F06D. Scomposizione dei conti congelati, senza selezione o modifica dei piani."""
import os
for variabile in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[variabile]='1'
import sys, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

radice, privato, pubblico = map(Path, sys.argv[1:])
sys.path.insert(0,str(radice/'f06'))
from motore_c import prepara
from strategia import SCENARI
privato.mkdir(exist_ok=True,parents=True)
pubblico.mkdir(exist_ok=True,parents=True)
finestre = {str(2020+i):(i*12,min(82,(i+1)*12)) for i in range(7)}
finestre.update({'2020-22':(0,36),'2020-23':(0,48),'2024-26':(48,82),'2023-26':(36,82),'totale':(0,82)})

def simulatore(area,d):
    arr=tuple(d[k] for k in ('op','lo','pc','ok','conf','med'))+(d['div'] if area=='TR' else None,)
    motore=prepara(d,arr,d['vol'])
    with np.load(radice/'work/W31/privato/distanze/FULL_I.npz') as z:
        distanze=z[area][:,d['ix']]
    def simula(scenario,intervento):
        ids,w,mode,br,cp,shock=(d['FULL_'+k] for k in ('ids','w','mode','br','cap','shock'))
        dist=np.where(br[:,None],distanze,.055)
        lag,volume,bp,slip=SCENARI[scenario]
        fisso=1
        if intervento=='I':
            ids=np.full_like(ids,int(d['bm']))
            w=np.zeros_like(w)
            w[:,0]=1.
            mode=np.ones_like(mode)
            cp=np.ones_like(cp)
            shock=np.zeros_like(shock)
        if intervento in ('senza_stop','I'): dist=np.ones_like(dist)
        if intervento in ('senza_ritardo','senza_costi_ritardo'): lag=0
        if intervento in ('senza_costi','senza_costi_ritardo'): fisso=bp=slip=0
        if intervento=='senza_fisso': fisso=0
        if intervento=='senza_proporzionale': bp=0
        if intervento=='senza_slittamento': slip=0
        y,f,log,counts=motore(area,ids,w,mode,dist,cp,0,d['mo'][-1],lag,bp,slip,1,volume,shock,
                             variante='E',vincolo='J',fisso=fisso)
        f['id']=d['ix'][f['id']]
        if intervento in ('senza_stop','I'): assert not f['stop'].any() and not counts['avvisi']
        return y,f
    return simula

def scrivi(nome,righe):
    p=pubblico/(nome+'.csv')
    pd.DataFrame(righe).to_csv(p,index=False,float_format='%.10g')
    assert p.stat().st_size<100000

def data(k):
    return str(giorni[k])[:10]

def misure(y,s,t):
    v=y[s:t+1]
    dd=v/np.maximum.accumulate(v)-1
    minimo=s+dd.argmin()
    picco=s+y[s:minimo+1].argmax()
    recupero=np.flatnonzero(y[minimo+1:]>=y[picco])
    durata=(giorni[t]-giorni[s])/np.timedelta64(1,'D')/365.2425
    return dict(inizio=data(s),fine=data(t),saldo_inizio=y[s],saldo_fine=y[t],
                rendimento=100*(y[t]/y[s]-1),CAGR=100*((y[t]/y[s])**(1/durata)-1),
                MaxDD=100*dd.min(),picco=data(picco),minimo=data(minimo),
                saldo_picco=y[picco],saldo_minimo=y[minimo],
                recupero=data(minimo+1+recupero[0]) if len(recupero) else '',
                saldo_recupero=y[minimo+1+recupero[0]] if len(recupero) else None,
                nuovo_massimo_storico=bool(y[picco]>max(y[:picco],default=0)))

def flussi(nome,y,f,d):
    # Le distribuzioni sono accantonate, non rimesse nel budget.
    op,div=d['op'],d['div']
    mappa={j:i for i,j in enumerate(d['ix'])}
    J=np.array([mappa[j] for j in f['id']])
    K=f['day']
    Q=f['qty']
    P=f['price']
    F=f['fee']
    np.testing.assert_allclose(F,1+.0015*abs(P*Q),atol=1e-8,rtol=0)
    # Le vendite urgenti in coda sono registrate come ordini ordinari con prezzo ridotto.
    urgenza=(f['stop']==1)|((Q<0)&(P!=op[K,J]))
    slittamento=np.where(urgenza,abs(P*Q)*.001/.999,0)
    q=np.zeros_like(op)
    np.add.at(q,(K,J),Q)
    q=np.cumsum(q,axis=0)
    assert q.min()>=0 and K.max()<len(op)-1
    cassa=10000-np.r_[0,np.bincount(K,weights=P*Q+F,minlength=len(op)-1).cumsum()]
    assert cassa.min()>=-1e-6
    acc=(q[:-1]*div[1:]).sum(axis=1).cumsum()
    riconciliato=cassa[1:]+acc+(q[:-1]*op[1:]).sum(axis=1)
    np.testing.assert_allclose(riconciliato,y[1:],atol=1e-6,rtol=0)
    pos=(q[:-1]>0).sum(axis=1)
    investito=(q[:-1]*op[:-1]).sum(axis=1)/y[:-1]
    pnl=q[:-1]*(np.diff(op,axis=0)+div[1:])
    np.add.at(pnl,(K,J),Q*(op[K,J]-P)-F)
    np.testing.assert_allclose(pnl.sum(axis=1),np.diff(y),atol=1e-6,rtol=0)
    for periodo,(s,t) in tagli.items():
        b=(K>=s)&(K<t)
        netti=pnl[s:t].sum(axis=0)
        utili=np.sort(netti[netti>0])
        perdite=netti[netti<0].sum()
        costi=F[b].sum()+slittamento[b].sum()
        fl.append(dict(area=area,periodo=periodo,conto=nome,sedute=t-s,con_posizioni=(pos[s:t]>0).sum(),
                       piu_di_due=(pos[s:t]>2).sum(),investito_pct=100*investito[s:t].mean(),
                       strumenti=((q[s:t].max(axis=0)>0)|(netti!=0)).sum(),
                       movimenti=b.sum(),stop_e_coda=urgenza[b].sum(),controvalore=abs(P[b]*Q[b]).sum(),
                       fisso=b.sum(),proporzionale=F[b].sum()-b.sum(),slittamento=slittamento[b].sum(),
                       lordo_stessi_ordini=netti.sum()+costi,netto=netti.sum(),utili_netti=utili.sum(),
                       perdite_nette=perdite,quota_primi3_utili_pct=100*utili[-3:].sum()/utili.sum() if len(utili) else None,
                       errore_max=abs(riconciliato[s:t]-y[s+1:t+1]).max()))

def piani(d,y):
    df=pd.read_csv(radice/'f06/diagnosi'/f'mesi_{area}.csv')
    assert len(df)==82 and np.array_equal(df.mese.values,giorni[d['mo'][:-1]].astype('datetime64[M]').astype(str))
    # Controllo dell'indice teorico e dei due piani aperti a quote frazionarie.
    op=d['op']
    bm=int(d['bm'])
    r=(op[1:]+d['div'][1:])/op[:-1]-1
    X={'indice':r[:,bm]}
    for lag in (0,1):
        indici=np.maximum(np.arange(len(r))-lag,0)
        w=d['FULL_w'][indici]
        w[:lag]=0
        j=np.where(w>0,d['FULL_ids'][indici],bm)
        X[f'ideale{lag}']=(w*np.take_along_axis(r,j,axis=1)).sum(axis=1)
    for nome,rr in X.items():
        np.testing.assert_allclose(100*np.add.reduceat(np.log1p(rr),d['mo'][:-1]),df[nome],atol=1e-7,rtol=0)
    for periodo,(s,t) in tagli.items():
        u,v=finestre[periodo]
        tot=df.iloc[u:v].sum(numeric_only=True)
        a={k+'_log':tot[k] for k in ('indice','cassa','primo','secondo','ritardo')}
        a['residuo_EJ_log']=100*np.log(y[t]/y[s])-tot.ideale1
        assert abs(sum(a.values())-100*np.log(y[t]/y[s]))<1e-7
        ideale.append(dict(area=area,periodo=periodo,**{k:100*np.expm1(tot[k]/100) for k in X},
                           EJ=100*(y[t]/y[s]-1),**a))

assert __debug__
fl,ideale,controlli,impronte=[],[],[],[]
for area in ('TR','USA','EU'):
    with np.load(radice/f'run/{area}_piani.npz') as z:d=dict(z)
    giorni=d['days']
    assert d['mo'][0]==0 and d['mo'][-1]==len(giorni)-1
    tagli={p:(d['mo'][i],d['mo'][j]) for p,(i,j) in finestre.items()}
    simula=simulatore(area,d)
    saldi,ordini,cat,meta,varianti={},{},[],[],[]
    with np.load(radice/f'run/{area}_testnav.npz') as test, np.load(radice/f'run/{area}_rischionav.npz') as risk, np.load(radice/f'run/{area}_rischioordini.npz') as orig:
        for archivio in [test,risk]: np.testing.assert_array_equal(giorni,archivio['days'])
        for sc in SCENARI:
            i,fi=simula(sc,'I')
            assert len(fi)==1 and fi[0]['qty']>0
            saldi['I_'+sc],ordini['I_'+sc]=i,fi
            serie={'I':i}
            for var in ['EJ','G','EK']:
                ar=test if var=='G' else risk
                for ramo in ['H','BP']:
                    serie[ramo+'_'+var]=ar[f'lungo_FULL_{sc}_{ramo}_{var}']
                curve=np.array([ar[f'lungo_{g:02}{side}_{sc}_H_{var}'] for g in range(1,16) for side in 'AB'])
                assert (curve[:,0]==10000).all() and curve.shape==(30,len(giorni))
                for periodo,(s,t) in tagli.items():
                    rit=100*(curve[:,t]/curve[:,s]-1)
                    ri=100*(i[t]/i[s]-1)
                    dd=100*(curve[:,s:t+1]/np.maximum.accumulate(curve[:,s:t+1],axis=1)-1).min(axis=1)
                    meta.append(dict(area=area,scenario=sc,metodo=var,periodo=periodo,meta=len(rit),
                                     positive=(rit>0).sum(),sopra_I=(rit>ri).sum(),rendimento_I=ri,
                                     mediana=np.median(rit),q25=np.percentile(rit,25),q75=np.percentile(rit,75),
                                     MaxDD_mediano=np.median(dd)))
            for nome,y in serie.items():
                for periodo,(s,t) in tagli.items():
                    cat.append(dict(area=area,scenario=sc,conto=nome,periodo=periodo,**misure(y,s,t)))
            base,fbase=simula(sc,'base')
            np.testing.assert_array_equal(serie['H_EJ'],base)
            np.testing.assert_array_equal(orig[f'lungo_FULL_{sc}_H_EJ'],fbase)
            controlli.append(dict(area=area,scenario=sc,replica_EJ='identica',movimenti_EJ=len(fbase),
                                  primo_EJ=data(fbase[0]['day']),acquisto_I=data(fi[0]['day'])))
            if sc!='c1': continue
            flussi('H_EJ',base,fbase,d)
            flussi('I',i,fi,d)
            piani(d,base)
            for caso in ('base','senza_fisso','senza_proporzionale','senza_slittamento','senza_ritardo',
                         'senza_stop','senza_costi','senza_costi_ritardo'):
                y,f=(base,fbase) if caso=='base' else simula(sc,caso)
                saldi[caso],ordini[caso]=y,f
                for periodo,(s,t) in tagli.items():
                    m=misure(y,s,t)
                    varianti.append(dict(area=area,scenario=sc,caso=caso,periodo=periodo,**m,
                                         scarto_pp=m['rendimento']-100*(base[t]/base[s]-1),
                                         movimenti=((f['day']>=s)&(f['day']<t)).sum()))
    for nome,valori in [('saldi',saldi),('ordini',ordini)]:
        path=privato/f'{area}_{nome}.npz'
        np.savez_compressed(path,days=giorni,**valori)
        impronte.append(hashlib.sha256(path.read_bytes()).hexdigest()+'  '+path.name)
    scrivi('cataloghi_'+area,cat)
    scrivi('meta_'+area,meta)
    scrivi('varianti_'+area,varianti)
    print(area,'verificata',flush=True)
scrivi('flussi',fl)
scrivi('attribuzione',ideale)
scrivi('repliche',controlli)
(pubblico/'privati.sha256').write_text('\n'.join(impronte)+'\n')
