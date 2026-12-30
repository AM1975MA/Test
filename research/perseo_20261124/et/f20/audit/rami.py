"""Verifica dei rami confrontabili con i percorsi interi e sensibilità a tre mesi."""
from contextlib import ExitStack
from pathlib import Path
import csv,sys
import verifica as v
import numpy as np
assert __debug__

def spese(o,inizio,fine):
    c=np.cumsum(np.r_[0.,o['fee']])
    return c[np.searchsorted(o['day'],fine)]-c[np.searchsorted(o['day'],inizio)]

def confronta(rami,azioni,attese,val,ordini,vg,og):
    n=len(val);k=azioni[:,1].astype(int);dur=azioni[:,9].astype(int)
    ok=k+10<n
    assert rami.shape==(len(k),5,3)
    assert np.isfinite(rami[ok]).all() and np.isnan(rami[~ok]).all()
    # I primi quattro rami usano g. Il quinto agisce immediatamente senza g.
    z=rami[ok];j=k[ok];scelte=dur[ok]
    assert (z[:,:,0]>0).all() and (z[:,:,1]>=0).all()
    richieste=np.array([0,1,3,5,0])
    att=z[:,:,2]
    assert (np.floor(att)==att).all()
    v.assert_same(att,np.minimum(att[:,3,None],richieste))
    assert (att[:,3]>=1).all()
    # Se il piano cambia o una protezione interrompe il rinvio,
    # le durate richieste diverse con stessa durata effettiva coincidono.
    ripetuti=0
    for a,b in [(1,2),(2,3)]:
        pari=att[:,a]==att[:,b]
        v.assert_same(z[pari,a],z[pari,b])
        ripetuti+=pari.sum()
    i=np.searchsorted(richieste[:4],scelte)
    v.assert_same(richieste[i],scelte)
    q=z[np.arange(len(z)),i]
    seg=np.r_[k[1:],n][ok]
    sospese=np.searchsorted(attese,seg)-np.searchsorted(attese,j)
    v.assert_same(q[:,2],sospese)
    # Dopo la prima decisione l'intero conto segue la stessa politica g
    # dei rami isolati, a meno di ulteriori rinvii entro l'orizzonte.
    ritardate=k[dur>0]
    dopo=np.searchsorted(ritardate,j,'right')
    valide=np.r_[ritardate,n][dopo]>=j+10
    v.assert_same(q[valide,0],val[j[valide]+10])
    costo=spese(ordini,j[valide],j[valide]+10)
    dc=float(abs(costo-q[valide,1]).max(initial=0.))
    assert dc<1.e-7
    # Nello stato comune con g, il ramo immediato continua esattamente
    # come il riferimento g per l'intero orizzonte, anche al primo rinvio.
    pref=j<=np.r_[ritardate,n][0]
    v.assert_same(z[pref,0,0],vg[j[pref]+10])
    costo_g=spese(og,j[pref],j[pref]+10)
    dg=float(abs(costo_g-z[pref,0,1]).max(initial=0.))
    assert dg<1.e-7
    return dict(decisioni=len(k),mature=int(ok.sum()),rinvii=int((scelte>0).sum()),
                ramo_scelto=int(valide.sum()),rinvii_verificati=int((valide&(scelte>0)).sum()),
                immediato_g=int(pref.sum()),coppie_interrotte=int(ripetuti),errore_costi=max(dc,dg))

def omissioni(m,sc,nav,mo,d,forti):
    pref='lungo_FULL_'+sc+'_'
    a=np.diff(np.log(nav[pref+'P'][mo]))
    tempo=np.arange(len(a))
    for base in 'Zg':
        b=np.diff(np.log(nav[pref+base][mo]))
        for tag,mask in [('ord22',(tempo>=24)&(tempo<47)&~forti),('ord44',(tempo<47)&~forti),
                         ('intero',tempo>=0),('forti',forti)]:
            j=tempo[mask]
            favorevoli=j[np.argsort(-(a[j]-b[j]),kind='stable')]
            assert len(j)>3
            def vantaggio(q):
                return 100*(np.exp(a[q].sum())-np.exp(b[q].sum()))
            mesi=','.join(str(d[mo[t]])[:7] for t in favorevoli[:3])
            yield dict(area=m,scenario=sc,regola='P',base=base,periodo=tag,n=len(j),
                       delta_pp=vantaggio(j),senza_1_pp=vantaggio(favorevoli[1:]),
                       senza_3_pp=vantaggio(favorevoli[3:]),tre_mesi=mesi)

def valuta(m):
    valori=[];analisi=[]
    with ExitStack() as st:
        def apri(name):return st.enter_context(np.load('sim20/'+m+'_'+name+'.npz'))
        nav,ordini,azioni,attese,rami=[apri(n) for n in ('nav','ordini','azioni','attese','rami')]
        with np.load(f'sim8/{m}_mercato.npz') as e:
            mo=e['mo'];d=e['days']
        with np.load(f'orig/run/{m}_rischionav.npz') as rr:h=rr['lungo_FULL_c1_H_EJ'][mo]
        forti=h[1:]/h[:-1]>=1.1
        assert set(rami.files)=={f'lungo_{g}_{s}_P' for s in v.SCENARI for g in v.GRUPPI}
        for sc in v.SCENARI:
            analisi.extend(omissioni(m,sc,nav,mo,d,forti))
            for g in v.GRUPPI:
                chiave=f'lungo_{g}_{sc}_P'
                rif=chiave[:-1]+'g'
                try:
                    risultato=confronta(rami[chiave],azioni[chiave],attese[chiave],
                                        nav[chiave],ordini[chiave],nav[rif],ordini[rif])
                except Exception:
                    print('Anomalia di ramo',m,chiave,flush=True)
                    raise
                valori.append(dict(area=m,scenario=sc,gruppo=g,**risultato))
    report=[]
    for sc in v.SCENARI:
        for ampiezza in [1,30]:
            sub=[r for r in valori if r['scenario']==sc and (r['gruppo']=='FULL')==(ampiezza==1)]
            assert len(sub)==ampiezza
            t={k:(max if k=='errore_costi' else sum)(r[k] for r in sub) for k in risultato}
            report.append(dict(area=m,scenario=sc,composizioni=ampiezza,**t))
    return report,analisi

if __name__=='__main__':
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent
    dest.mkdir(parents=True,exist_ok=True)
    records=[];sens=[]
    for area in sys.argv[2:] or ['TR','USA','EU']:
        out,om=valuta(area)
        records.extend(out);sens.extend(om)
    v.scrivi(dest/'rami.csv',records)
    v.scrivi(dest/'omissioni.csv',sens)
    print({k:sum(r[k] for r in records) for k in ('decisioni','mature','ramo_scelto','rinvii_verificati','immediato_g')})
