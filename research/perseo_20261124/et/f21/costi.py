"""Diagnosi a scelte e quantità congelate. Il rimborso resta in cassa, anche sotto stress."""
import pandas as pd,numpy as np,sys
from contextlib import ExitStack
from pathlib import Path
from criteri import S,eta
out=Path('f21/risultati');rows=[];pareggi=[]
for m in sys.argv[1:] or ['TR','USA','EU']:
    with ExitStack() as st:
        def ar(k,src='sim21'):return st.enter_context(np.load(f'{src}/{m}_{k}.npz'))
        mo=ar('mercato','sim8')['mo'];a,b=mo[24],mo[60]
        v,o=ar('nav'),ar('ordini');p,q=ar('nav','sim20'),ar('ordini','sim20')
        h=ar('nav','sim3')['lungo_FULL_c1_H'][mo]
        mask=(h[1:]/h[:-1]<1.1);mask[:24]=False;mask[47:]=False
        for sc in S:
            for nm in 'ZgpSMFCTVAP':
                kk=f'lungo_FULL_{sc}_'+('P' if nm=='p' else nm)
                x,od=(p[kk],q[kk]) if nm=='p' else (v[kk],o[kk])
                fisso=np.bincount(od['day'],minlength=len(x)-1)
                variabile=np.bincount(od['day'],od['fee']-1,minlength=len(x)-1)
                def cum(c):
                    return np.r_[0,np.where(np.arange(len(c))>=a,c,0).cumsum()]
                def misura(c):
                    u=x+cum(c);r=u[mo[1:]]/u[mo[:-1]]
                    return 100*(np.prod(r[mask])-1)
                meta=dict(area=m,scenario=sc,regola=nm)
                for nome,c in [('tutte',fisso+variabile),('fisse',fisso),('variabili',variabile)]:
                    for pz in (0,10,25,50,75,100):
                        u=x+cum(c)*pz/100.
                        rows.append(dict(**meta,tipo=nome,rimborso_pct=pz,ord22=misura(c*pz/100),continuo23=100*(u[mo[47]]/u[a]-1),
                            r36=100*(u[b]/u[a]-1),stallo=int((eta(u)[a+1:b+1]>=63).sum()),sotto_base=int((u[a+1:b+1]<u[a]).sum())))
                    lo=0.;hi=1.
                    if misura(c*0)>=0:hi=0.
                    elif misura(c)<0:hi=np.nan
                    else:
                        for _ in range(50):
                            mid=(lo+hi)/2
                            if misura(c*mid)>=0:hi=mid
                            else:lo=mid
                        assert abs(misura(c*hi))<1e-8
                    pareggi.append(dict(**meta,tipo=nome,spesa22=np.add.reduceat(c,mo[:-1])[mask].sum(),
                                      rimborso_pareggio_pct=hi*100,ord22_rimborso_integrale=misura(c)))
for tab,k in [(pareggi,'pareggi'),(rows,'sensibilita')]:
    pd.DataFrame(tab).to_csv(out/(k+'.csv'),index=False,float_format='%.10g')
