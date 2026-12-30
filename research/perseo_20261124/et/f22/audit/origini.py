"""Verifica delle proposte interne g e delle origini dei cambi nei conti esterni."""
import sys
from pathlib import Path
from contextlib import ExitStack
import numpy as np
import verifica as v

def esamina(m):
    base,p,d,mo=v.mercato_esteso(Path('orig'),Path('sim8'),m)
    n=len(d)
    with ExitStack() as stack:
        def apri(src,cosa):
            return stack.enter_context(np.load(Path(src)/f'{m}_{cosa}.npz'))
        pr=apri('sim13r','piani')
        nav,ordini,azioni,limiti,rami=[apri('sim22',r) for r in ['nav','ordini','azioni','limiti','rami']]
        result=[]
        for sc in v.SCENARI:
            riepilogo=dict(area=m,scenario=sc,proposte_g=0,proposte_esterne=0,limiti=0,
                      eventi_P=0,completi_P=0,completi_prima_di_nuova_modulazione=0,
                      saldi_uguali=0,scarto_spesa=0.,scarto_plusvalenza=0.)
            for g in v.GRUPPI:
                Z=tuple(pr[g+'_Z_'+key] for key in ('ids','w','q'))
                ids,w,quote=Z
                if sc.startswith('c'):
                    # Unica azione di g, sempre intera. Controllo su tutte le origini di stima.
                    with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as z:dist=z[m]
                    mass=v.tetto(p,base,g,*Z[:2])
                    with np.load(f'sim22/{m}_{g}_{sc}_fit.npz') as fit:
                        tr=fit['z']
                        ext=np.zeros((len(tr),24))
                        ext[:,:9]=tr
                        ext[:,9]=1.
                    key=f'lungo_{g}_{sc}_g'
                    r=v.conto(p,sc,0,*Z,base[g+'_br'],mass,dist,nav[key],ordini[key],(ext,np.empty((0,9))))
                    assert r['eventi']==r['intere']==len(tr)
                    riepilogo['proposte_g']+=len(tr)
                for nome in (['lungo','breve'] if g=='FULL' else ['lungo']):
                    for regola in v.F22:
                        key=f'{nome}_{g}_{sc}_{regola}'
                        z=azioni[key]
                        k,a=z[:,1:3].astype(int).T
                        o=ordini[key]
                        t,j=o['day'].astype(int),o['id'].astype(int)
                        q=o['qty']
                        # Ultimo ingresso prima dell'asta, su posizione precedentemente nulla.
                        dopo,*_=v.intervalli(t,j,q,n)
                        apertura=(q>0)&(dopo==q)
                        inizio=np.sort(j[apertura]*n+t[apertura])
                        al=np.searchsorted(inizio,a*n+k)-1
                        assert (al>=0).all() and np.array_equal(inizio[al]//n,a)
                        plus=p['pc'][k,a]/p['op'][inizio[al]%n,a]-1
                        maxerr=float(abs(z[:,8]-plus).max(initial=0.))
                        assert maxerr<1.e-10
                        riepilogo['scarto_plusvalenza']=max(maxerr,riepilogo['scarto_plusvalenza'])
                        riepilogo['proposte_esterne']+=len(k)
                        q0,q1,asset=limiti[key][:,:3].astype(int).T
                        def peso(x):
                            h=x-int(sc[1])
                            return np.sum(w[h]*np.equal(ids[h],asset[:,None]),axis=1)*quote[h,0]
                        assert np.allclose(peso(q0),peso(q1),rtol=0.,atol=1.e-12)
                        riepilogo['limiti']+=len(asset)
                        if nome!='lungo' or g!='FULL' or regola!='P':continue
                        traccia=rami[key]
                        spese=rami[key+'_spesa']
                        vcont=nav[key]
                        # Altre proposte al 100% non modificano il piano g del ramo.
                        ridotti=k[z[:,9]<1.]
                        prossima=np.r_[ridotti,n][np.searchsorted(ridotti,k,'right')]
                        completi=k+10<n
                        validi=(prossima>=k+10)&completi
                        selezione=np.select([z[:,9]==0.,z[:,9]==.5],[1,2],default=0)
                        giorni=k[:,None]+np.arange(11)
                        comp=completi[:,None]&(giorni<=prossima[:,None])
                        assert np.array_equal(traccia[np.arange(len(k)),selezione][comp],vcont[giorni[comp]])
                        si=np.flatnonzero(validi)
                        costi=np.cumsum(np.r_[0.,o['fee']])
                        spesa=costi[np.searchsorted(t,k[si]+10)]-costi[np.searchsorted(t,k[si])]
                        diff=float(abs(spesa-spese[si,selezione[si]]).max(initial=0.))
                        assert diff<1.e-7
                        riepilogo.update(eventi_P=len(k),completi_P=int(completi.sum()),
                            completi_prima_di_nuova_modulazione=len(si),
                            saldi_uguali=int(comp.sum()),scarto_spesa=diff)
            print(riepilogo,flush=True)
            result.append(riepilogo)
    return result

if __name__=='__main__':
    rows=[]
    for m in ['TR','USA','EU']:rows.extend(esamina(m))
    v.scrivi(Path(__file__).with_name('origini.csv'),rows)
