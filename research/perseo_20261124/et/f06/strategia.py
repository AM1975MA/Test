"""Interfaccia per la replica di ricerca su piani H congelati. Nessun collegamento a broker."""
import argparse
from pathlib import Path
import numpy as np
from motore_c import prepara

SCENARI={'c1':(1,.1,15,10),'c2':(2,.1,15,10),'s1':(1,.01,30,50),'s2':(2,.01,30,50)}
VARIANTI=('G','E','EJ','EK','EX')
def simula_h(dati, distanze, area, gruppo='FULL', variante='EJ', scenario='c1', mese=0):
    """Restituisce saldi alle aperture, movimenti con ID originali, controlli e metriche di esecuzione."""
    if variante not in VARIANTI or mese not in (0,48) or area not in ('TR','EU','USA'):
        raise ValueError('Configurazione non coperta dal confronto')
    arr=tuple(dati[k] for k in ('op','lo','pc','ok','conf','med'))+(dati['div'] if area=='TR' else None,)
    motore=prepara(dati,arr,dati['vol'])
    ids,w,mode,br,cp,shock=(dati[gruppo+'_'+k] for k in ('ids','w','mode','br','cap','shock'))
    assert np.all((w>=0)&(w<=1)) and (w.sum(1)<=1+1e-10).all()
    assert (ids[w>0]<len(dati['ix'])).all()
    lag,volume,bp,slip=SCENARI[scenario]
    dist=distanze if br.all() else np.where(br[:,None],distanze,.055)
    start=dati['mo'][mese]
    y,f,log,counts=motore(area,ids,w,mode,dist,cp,start,dati['mo'][-1],lag,bp,slip,1,volume,shock,
                         variante=variante[0],vincolo=variante[1:])
    f['id']=dati['ix'][f['id']]
    return y,f,log,counts
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('radice',type=Path,help='Radice del fascicolo F06 estratto')
    parser.add_argument('--tutto',action='store_true',help='Verifica anche 90 metà e altri tre scenari')
    opt=parser.parse_args()
    assert __debug__
    from contextlib import ExitStack
    cartella=opt.radice/'run'
    sets=['FULL']+([f'{i:02}{side}' for i in range(1,16) for side in 'AB'] if opt.tutto else [])
    n=0
    for area in ('TR','USA','EU'):
        with np.load(cartella/f'{area}_piani.npz') as z:d=dict(z)
        with ExitStack() as st:
            ar={k:st.enter_context(np.load(cartella/f'{area}_{k}.npz')) for k in ('testnav','testordini','rischionav','rischioordini')}
            for g in sets:
                with np.load(opt.radice/f'work/W31/privato/distanze/{g}_I.npz') as z:dist=z[area][:,d['ix']]
                for scenario in SCENARI if opt.tutto else ('c1',):
                    for mese in ((0,48) if g=='FULL' else (0,)):
                        for v in VARIANTI:
                            y,f,_,_=simula_h(d,dist,area,g,v,scenario,mese)
                            k='_'.join(['lungo' if mese==0 else 'breve',g,scenario,'H',v])
                            key='test' if len(v)==1 else 'rischio'
                            np.testing.assert_array_equal(y,ar[key+'nav'][k])
                            np.testing.assert_array_equal(f,ar[key+'ordini'][k])
                            start=d['mo'][mese];years=(d['days'][-1]-d['days'][start])/np.timedelta64(1,'D')/365.2425
                            if g=='FULL':
                                print(area,k,round(y[-1],2),round(100*((y[-1]/y[0])**(1/years)-1),2),round(100*min(y/np.maximum.accumulate(y)-1),2),len(f),flush=True)
                            n+=1
    print(n,'percorsi H verificati.')
if __name__=='__main__':main()
