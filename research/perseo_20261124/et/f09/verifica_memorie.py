"""Verifica F09. Ristima R e D per blocchi QR e segue gli esiti economici già maturati."""
import os
for nome in ('OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','OMP_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[nome]='1'
import sys, hashlib, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

assert __debug__
controllo8,dati,orig,precedenti,prove,destinazione=map(Path,sys.argv[1:])
spec=importlib.util.spec_from_file_location('verificatore08',controllo8)
v8=importlib.util.module_from_spec(spec)
spec.loader.exec_module(v8)
uguali,vicini=v8.uguali,v8.vicini
FIRME={Path(riga.split()[1]).name:riga.split()[0]
       for riga in (dati/'F02/privati.sha256').read_text().splitlines() if 'pred_' in riga}
GRUPPI=['FULL']+[f'{i:02}{a}' for i in range(1,16) for a in 'AB']
TAGLI=(36,48,72)

def riferimento(foglio,area,g,data,bank,keep,limite):
    """Sole osservazioni disponibili. Il riferimento F02 è letto per confronto ex post."""
    offset,mo,cal,log=data
    p=dati/f'F02/privato/pred_{g}_{area}.npz'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==FIRME[p.name]
    with np.load(p) as src:
        uguali(src['days'][:-1],cal)
        uguali(src['keep'],keep)
        uguali(src['mo'],mo)
        uguali(src['audit'][:,:2],np.c_[foglio['t'],foglio['h']])
        uguali(src['ids'],foglio['ids'])
        uguali(src['ends'],foglio['ends'])
        uguali(src['top'][:,0,0],foglio['coppie'][:,0])
        vicini(src['scores'][:,0],foglio['score'][:,0])
    assert foglio['ends'][0]==0 and foglio['ends'][-1]==len(foglio['ids'])
    assert len(foglio['score'])==len(foglio['ids'])
    # Per tutte le memorie l'istruzione cade sulla seconda seduta del mese.
    h0=mo[:-1]+1
    uguali(h0[foglio['t']],foglio['h'])
    # Esiti per la stima disponibili soltanto quando j + 21 + 5 <= h.
    osservazioni=[]
    apprendimenti=[]
    matrici=[]
    indici=[]
    pos=0
    minimo=999
    errore_b=errore_s=errore_w=0.
    for i,h in enumerate(h0[:limite]):
        pannello=v8.pannello(bank[i],keep)
        matrici.append(pannello)
        while pos<i and h0[pos]+26<=h:
            j=h0[pos]
            mature=v8.coorte(log[offset+j:offset+j+22],matrici[pos],j)
            if mature is not None:
                osservazioni.append(mature)
                indici.append(pos)
            pos+=1
        if len(indici)<12:continue
        k=len(apprendimenti)
        assert i==foglio['t'][k]
        a=h-h0[indici[-1]]-21
        assert a>=5
        minimo=min(minimo,a)
        ids,_,qualita,x=pannello
        sl=slice(*foglio['ends'][k:k+2])
        uguali(ids,foglio['ids'][sl])
        p1=np.ones(len(indici))
        p2=np.power(2.,(np.asarray(indici)-i)/12.)
        w=np.stack([p1/p1.sum(),p2/p2.sum()])
        complet=np.zeros((2,len(h0)))
        complet[:,indici]=w
        errore_w=max(errore_w,vicini(complet,foglio['pesi'][k,:2],1e-12))
        co=np.stack([v8.fit(osservazioni,peso,.1) for peso in w])
        sc=(x@co.T)*qualita[:,None]
        errore_b=max(errore_b,vicini(co,foglio['coef'][k,:2]))
        errore_s=max(errore_s,vicini(sc,foglio['score'][sl,:2]))
        ordini=np.argsort(-foglio['score'][sl,:2],axis=0,kind='stable')
        uguali(ids[ordini[:2].T],foglio['coppie'][k,:2])
        assert v8.confronta_ordini(sc,ids,foglio['coppie'][k,:2])==0
        apprendimenti.append((co,pannello))
    assert len(apprendimenti)==len(foglio['t'])
    return apprendimenti,dict(errore_coeff_RD=errore_b,errore_score_RD=errore_s,
                              errore_pesi_RD=errore_w,distacco_RD=minimo)

def differenza(saldi,a,b):
    """Riceve soltanto il prefisso che termina con l'apertura di fine misura."""
    assert saldi.shape==(b+1,5)
    log=np.log(saldi[b]/saldi[a])
    # L'argomento del massimo letto a ritroso individua l'ultimo pareggio al picco.
    eta=saldi[::-1].argmax(axis=0)
    perdita=np.clip(-log,0.,None)
    mancato=np.maximum(log[0]-log,0.) if saldi[b,0]>=1.1*saldi[a,0] else np.zeros(5)
    U=log-.5*perdita-.01*(eta>=63)-mancato
    return ((U[2]-U[1])+(U[4]-U[3]))/2.

def memoria(saldi,mo,t,h):
    """Ricalcolo online senza tabella di utilità future."""
    assert len(saldi)==mo[-1]+1 and np.isfinite(saldi).all() and (saldi>0).all()
    assert (saldi[0]==10000).all()
    qs=[]
    vantaggi=[]
    j=int(t[0])+1
    attuale=0.
    for mese,ora in zip(t,h):
        assert ora==mo[mese]+1
        while j<mese and mo[j+1]+5<=ora:
            b=mo[j+1]
            vantaggi.append(differenza(saldi[:b+1],mo[j],b))
            j+=1
        assert j==mese or mo[j+1]+5>ora
        n=len(vantaggi)
        sostegno=0.
        if n>=6:
            # La normalizzazione separata consente di contare l'età a partire dall'ultimo mese ammesso.
            expo=2.**(-np.arange(n-1,-1,-1)/12.)
            pesi=.5/n+.5*expo/expo.sum()
            assert abs(pesi.sum()-1)<1e-12
            diff=np.asarray(vantaggi)
            sostegno=(pesi@diff)/np.sqrt(pesi@np.square(diff)+1e-4)
        obiettivo=max(0.,min(.5,sostegno/2.))
        attuale=max(attuale-.1,min(attuale+.1,obiettivo))
        distacco=ora-mo[j] if n else 999
        assert distacco>=5
        qs.append((n,sostegno,obiettivo,attuale,distacco))
    return np.asarray(qs)

def verifica(area,g,saldi,data,bank,keep):
    offset,mo,cal,log=data
    p=v8.carica(precedenti/f'{area}_{g}_fit.npz')
    q=v8.carica(prove/f'{area}_{g}_fit.npz')
    for nome in ('t','h','ids','ends'):uguali(p[nome],q[nome])
    t,h=q['t'],q['h']
    assert np.all(np.diff(t)>0)
    A=len(t)
    for k,forma in [('coef',(A,3,9)),('coppie',(A,3,2)),('score',(len(q['ids']),3)),
                    ('n',(A,)),('affidabile',(A,)),('obiettivo',(A,)),('peso',(A,))]:
        assert q[k].shape==forma and np.isfinite(q[k]).all(),k
    blocchi,stat=riferimento(p,area,g,data,bank,keep,len(mo)-1)
    misure=memoria(saldi,mo,t,h)
    n,rho,obj,w,dist=misure.T
    uguali(n,q['n'])
    err_rho=vicini(rho,q['affidabile'],1e-12)
    err_w=max(vicini(obj,q['obiettivo'],1e-12),vicini(w,q['peso'],1e-12))
    assert np.all((q['peso']>=0)&(q['peso']<=.5))
    assert np.abs(np.diff(np.r_[0.,q['peso']])).max()<=.1+1e-12
    tagli=0
    for ultimo in TAGLI:
        fine=mo[ultimo]
        ok=t<ultimo
        corte=memoria(saldi[:fine+1].copy(),mo[:ultimo+1],t[ok],h[ok])
        uguali(misure[ok],corte)
        # Per le stime di graduatoria tutti gli ultimi esiti devono precedere il taglio.
        assert np.all(h[ok]<=fine-1)
        for k in np.flatnonzero(ok):
            ind=np.flatnonzero(p['pesi'][k,0]>0)
            assert np.all(mo[ind]+1+26<=h[k])
        tagli+=1
    err_coef=err_score=0.
    blocchi_segno=np.zeros(2,dtype=int)
    privo_di_effetto=0
    for k,(stima,pannello) in enumerate(blocchi):
        R,D=stima
        eta=np.array([w[k],.25,obj[k]])
        combinati=np.outer(1.-eta,R)+np.outer(eta,D)
        urto=combinati[:2]*R<0
        blocchi_segno+=urto.sum(axis=1)
        combinati[:2]=np.where(urto,0.,combinati[:2])
        err_coef=max(err_coef,vicini(combinati,q['coef'][k]))
        assert not np.any(p['coef'][k,0]*q['coef'][k,:2]<0)
        if w[k]==0:
            vicini(q['coef'][k,0],p['coef'][k,0])
            uguali(q['coppie'][k,0],p['coppie'][k,0])
        if obj[k]==0:
            vicini(q['coef'][k,2],p['coef'][k,0])
            uguali(q['coppie'][k,2],p['coppie'][k,0])
        ids,_,qualita,x=pannello
        sl=slice(*q['ends'][k:k+2])
        score=(x@combinati.T)*qualita[:,None]
        err_score=max(err_score,vicini(score,q['score'][sl]))
        ordini=np.argsort(-q['score'][sl],axis=0,kind='stable')
        uguali(ids[ordini[:2].T],q['coppie'][k])
        assert v8.confronta_ordini(score,ids,q['coppie'][k])==0
        if w[k]>0 and np.array_equal(q['coppie'][k,0],p['coppie'][k,0]):
            privo_di_effetto+=1
    def prima(mask):
        return str(cal[h[mask][0]])[:10] if mask.any() else ''
    return dict(area=area,gruppo=g,revisioni=A,proiezioni=len(p['ids']),tagli=tagli,
                prima_stima=prima(n>=0),prima_con_sei=prima(n>=6),primo_peso_B=prima(w>0),
                decisioni_con_sei=int((n>=6).sum()),distacco_economico=int(dist.min()),
                peso_B_positivo=int((w>0).sum()),peso_B_medio=w.mean(),peso_B_massimo=w.max(),
                correzioni_limitate=int((abs(w-obj)>1e-12).sum()),
                segni_fermati_B=blocchi_segno[0],segni_fermati_M=blocchi_segno[1],
                B_positivo_stessa_coppia_R=privo_di_effetto,
                variazioni_coppia_B=int(np.any(q['coppie'][:,0]!=p['coppie'][:,0],axis=1).sum()),
                variazioni_coppia_M=int(np.any(q['coppie'][:,1]!=p['coppie'][:,0],axis=1).sum()),
                variazioni_coppia_U=int(np.any(q['coppie'][:,2]!=p['coppie'][:,0],axis=1).sum()),
                **stat,errore_affidabilita=err_rho,errore_pesi_B_U=err_w,
                errore_coeff_BMU=err_coef,errore_score_BMU=err_score)

def area_intera(area,gruppi):
    t=pd.read_csv(dati/'W17/privato/universo.csv',keep_default_na=False)
    t=t[t.market==area].reset_index(drop=True)
    data=v8.dati_area(dati,area,t)
    offset,mo,cal,log=data
    bank=[v8.indicatori(log[h-127:h]) for h in offset+mo[:-1]+1]
    with np.load(orig/f'run/{area}_piani.npz') as z,np.load(precedenti/f'{area}_nav.npz') as nav:
        uguali(z['days'],nav['days'])
        uguali(z['days'][:-1],cal)
        uguali(z['mo'],mo)
        for g in gruppi:
            keep=np.ones(len(t),bool) if g=='FULL' else t[g].to_numpy(dtype=bool)
            saldi=np.column_stack([nav[f'lungo_{g}_c1_{n}'] for n in ('H','R','D','HR','HD')])
            yield verifica(area,g,saldi,data,bank,keep)

if __name__=='__main__':
    records=[]
    for area in ('TR','USA','EU'):
        records.extend(area_intera(area,GRUPPI))
        print(area,'verificata',flush=True)
    esiti=pd.DataFrame(records)
    assert len(esiti)==93
    esiti.to_csv(destinazione,index=False,float_format='%.10g')
    print(esiti[['revisioni','proiezioni','tagli','decisioni_con_sei','peso_B_positivo']].sum())
    print(esiti.filter(regex='^errore').max())
