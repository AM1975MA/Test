"""Esame descrittivo delle spese e delle uscite. Il rimborso delle commissioni non cambia le quantità."""
import numpy as np,pandas as pd,sys
from pathlib import Path
from contextlib import ExitStack
from criteri import S,eta
out=Path('f22/risultati');rows=[];loss=[];peranno=[]
def ret(x):return 100*(np.prod(x)-1)
def write(a,n):pd.DataFrame(a).to_csv(out/(n+'.csv'),index=False,float_format='%.10g')
def sotto(v):
    et=eta(v)
    return int((et[a+1:b+1]>=63).sum())
for m in sys.argv[1:] or ['TR','USA','EU']:
    with ExitStack() as st:
        def ar(k,src='sim22'):return st.enter_context(np.load(f'{src}/{m}_{k}.npz'))
        e=ar('mercato','sim8');op,div,mo,d=(e[k] for k in ('op','div','mo','days'))
        a,b=mo[24],mo[60]
        v,o=ar('nav'),ar('ordini');p,q=ar('nav','sim20'),ar('ordini','sim20');vd,od0=ar('nav','sim22d'),ar('ordini','sim22d')
        h=ar('nav','sim3')['lungo_FULL_c1_H'][mo]
        forti=h[1:]/h[:-1]>=1.1;t=np.arange(82)
        for sc in S:
            ex=f'lungo_FULL_{sc}_'
            for nm in 'ZgpMBNFRTQPD':
                kk=ex+('P' if nm in 'pD' else nm)
                x,od=(p[kk],q[kk]) if nm=='p' else (vd[kk],od0[kk]) if nm=='D' else (v[kk],o[kk])
                costi=np.bincount(od['day'],od['fee'],minlength=len(x)-1)
                # Rimborso conservato in cassa dal primo saldo del 2022. Nessun reinvestimento.
                rx=x+np.r_[0,np.where(np.arange(len(x)-1)>=a,costi,0).cumsum()]
                stp=od[od['stop']==1];k=stp['day'].astype(int);j=stp['id']
                # Vantaggio dello stop eseguito rispetto alla valorizzazione alla prima apertura successiva.
                comp=(-stp['qty'])*(stp['price']-op[k+1,j]-div[k+1,j])-stp['fee']
                # La perdita su uno stop rispetto all'apertura comprende il movimento intraday.
                imp=(-stp['qty'])*(stp['price']-op[k,j])
                ix=np.searchsorted(mo,k,side='right')-1
                cost=np.add.reduceat(costi,mo[:-1]);net=x[mo[1:]]/x[mo[:-1]]
                lordo=net+cost/x[mo[:-1]]
                nr=np.add.reduceat(np.bincount(od['day'],minlength=len(x)-1),mo[:-1])
                meta=dict(area=m,scenario=sc,regola=nm)
                for nome,mask in [('intero',t>=0),('ordinari',(t>=24)&(t<47)&~forti),('fino_nov23',(t>=24)&(t<47)),('36mesi',(t>=24)&(t<60)),
                     ('2022',(t>=24)&(t<36)),('2023',(t>=36)&(t<48)),('2024',(t>=48)&(t<60))]:
                    f=mask[ix]
                    rows.append(dict(**meta,periodo=nome,mesi=mask.sum(),netto=ret(net[mask]),lordo_mensile=ret(lordo[mask]),
                        oneri_composti=ret(lordo[mask])-ret(net[mask]),spesa=cost[mask].sum(),eseguiti=nr[mask].sum(),
                        stop=f.sum(),sopra=(comp[f]>0).sum(),sotto=(comp[f]<0).sum(),
                        effetto_apertura=100*(comp[f]/x[mo[ix[f]]]).sum(),impatto_intraday=100*(imp[f]/x[mo[ix[f]]]).sum()))
                peranno.append(dict(**meta,stallo=sotto(x),stallo_senza_spesa=sotto(rx),sotto_base=(x[a+1:b+1]<x[a]).sum(),
                    sotto_base_senza_spesa=(rx[a+1:b+1]<rx[a]).sum(),netto=100*(x[b]/x[a]-1),a_quote_fisse=100*(rx[b]/x[a]-1)))
                if sc=='c1':
                    for i in range(82):
                        f=ix==i
                        loss.append(dict(**meta,mese=str(d[mo[i]])[:7],forte=int(forti[i]),netto=100*(net[i]-1),oneri=100*cost[i]/x[mo[i]],
                            stop=f.sum(),stop_favorevoli=(comp[f]>0).sum(),effetto_apertura=100*comp[f].sum()/x[mo[i]],impatto_intraday=100*imp[f].sum()/x[mo[i]]))
    print(m,flush=True)
write(rows,'diagnosi');write(peranno,'rimborso');write(loss,'uscite_c1')
