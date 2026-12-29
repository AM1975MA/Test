"""Verifica degli invarianti su casi F10 e perturbazioni isolate in memoria."""
from pathlib import Path
import numpy as np
import verifica as v

assert __debug__
for m in ('TR','USA','EU'):
    base,p,d,mesi=v.mercato_esteso(Path('orig'),Path('sim8'),m)
    confronti=0
    rilevate=0
    with (np.load(f'sim10/{m}_piani.npz') as p10,np.load(f'sim9/{m}_piani.npz') as p9,
          np.load(f'sim10/{m}_nav.npz') as n10,np.load(f'sim10/{m}_ordini.npz') as o10):
        for g in v.GRUPPI:
            storico={k:tuple(f[g+'_'+k+'_'+tag] for tag in ('ids','w','q'))
                     for k,f in [('J',p10),('G',p10),('Z',p9)]}
            # Caso limite. Nessun cambio di graduatoria, rientro di G, selettori su J.
            voci={u:storico['G' if u in ('Q','T','U','E') else 'J'] for u in v.REGOLE}
            H,conteggio=v.verifica_trasmissione(g,base,p,d,mesi,voci,storico)
            if g!='FULL':continue
            with np.load(f'orig/work/W31/privato/distanze/{g}_I.npz') as z: dist=z[m]
            for b in (0,48):
                for sc in v.SCENARI:
                    for r in ['J','G']:
                        key=('lungo' if b==0 else 'breve')+'_'+g+'_'+sc+'_'+r
                        vals,a=n10[key],o10[key]
                        ids,w,q=storico[r]
                        cap=v.tetto(p,base,g,ids,w)
                        def run(av=a,s=vals):
                            return v.conto(p,sc,mesi[b],ids,w,q,base[g+'_br'],cap,dist,s,av)
                        res=run()
                        confronti+=1
                        if sc=='c1' and b==0 and r=='J':
                            for k in ['fee','price','qty','day','nav']:
                                aa=a.copy()
                                vv=vals.copy()
                                if k=='nav':vv[99]+=.01
                                else:aa[k][0]+=.5 if k!='day' else 1
                                try:run(aa,vv)
                                except AssertionError:
                                    rilevate+=1
                                    continue
                                raise ValueError(k)
    assert confronti==16 and rilevate==5
    print(m,'conti F10 riconciliati',confronti,'anomalie introdotte e rilevate',rilevate)
