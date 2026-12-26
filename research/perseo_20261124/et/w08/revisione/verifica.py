"""Verifica W08 da eseguire dalla radice dopo ritardo.py. Nessun import dal broker."""
from pathlib import Path
import numpy as np
import pandas as pd
p=Path("W08")
nav,old,ordini,ref=[np.load(f"{k}/{file}.npz") for file in ("nav","ordini") for k in ("W08","W07")]
targets=np.load(p/'obiettivi.npz')
def leggi(nome):
    return pd.read_csv(p/(nome+".csv")).set_index(["area","modello"]).sort_index()
conti,attr,conc,mese,ev=[leggi(f) for f in ("conti","attribuzione","concentrazione","mensili","eventi")]
def vicino(a,b):
    np.testing.assert_allclose(a,b,rtol=0,atol=1.e-6)
def crescita(r,anni):
    return 100*(r**(1/anni)-1)
tot=stop=giorni=confronti=righe=0
errore=0
for m in ["TR","USA","EU"]:
    q=np.load("D2/tmp/prices_"+m+".npz")
    d=pd.DatetimeIndex(nav[m+"_date"])
    assert np.array_equal(d,old[m+"_date"]) and np.array_equal(d,q["dates"])
    assert d.is_monotonic_increasing and d.is_unique
    mesi=np.unique(d.to_numpy().astype('datetime64[M]'),return_index=True)[1]
    assert len(mesi)==83 and mesi[-1]==len(d)-1
    O,L,PC,dist,ok=[q[k] for k in ("O","L","PC","dist","observed")]
    for model in ["E0414","S11"]:
        ind=(m,model)
        code=m+'_'+model+'_'
        for nom,prev in [('base','base'),('tutto_1','lag')]:
            key=m+'_archivio_'+model+'_'+prev
            assert np.array_equal(old[key],nav[code+nom])
            assert np.array_equal(ref[key],ordini[code+nom])
            confronti+=1
        table=conti.loc[ind].set_index(['scenario','mesi'])
        lista=['base','mensile','intermedio','obiettivi','rischio','mensile_rischio','intermedio_rischio','tutto_1','tutto_2']
        r={}
        for scenario in lista:
            lag=2 if scenario=='tutto_2' else int('rischio' in scenario or scenario=='tutto_1')
            v=nav[code+scenario]; f=ordini[code+scenario]
            r[scenario]=v[mesi[1:]]/v[mesi[:-1]]
            tot+=len(f);stop+=f['stop'].sum().item();giorni+=len(d)
            assert np.all(np.diff(f['day'].astype(int))>=0) and f['day'][-1]<len(d)-1
            j=f["day"].astype(int); i=f['id'].astype(int)
            assert ok[j,i].all() and (j>=lag).all()
            st=f['stop']>0
            soglia=PC[j,i]*(1-dist[j-lag,i])
            px=O[j,i].copy()
            assert np.all((px[st]<=soglia[st]) | ((L[j[st],i[st]]>0)&(L[j[st],i[st]]<=soglia[st])))
            assert (f['qty'][st]<0).all()
            px[st]=np.minimum(px[st],soglia[st])
            vicino(px,f['price'])
            fees=1+.0015*abs(px*f['qty'])
            vicino(fees,f['fee'])
            # Contabilità per singola seduta da cassa, quote e prezzi di apertura.
            cassa=10000.;pos={};k=0
            for giorno,patrimonio in enumerate(v):
                atteso=cassa+sum(qty*O[giorno,id_] for id_,qty in pos.items())
                errore=max(errore,abs(atteso-patrimonio))
                while k<len(f) and j[k]==giorno:
                    titolo=i[k]
                    cassa-=fees[k]+px[k]*f['qty'][k]
                    pos[titolo]=pos.get(titolo,0.)+f['qty'][k]
                    assert pos[titolo]>-1e-6
                    if abs(pos[titolo])<1e-11: del pos[titolo]
                    k+=1
                assert cassa>-1e-6
                if giorno<len(d)-1:
                    for titolo,qty in pos.items():
                        if ok[giorno,titolo] and qty>1e-10:
                            lim=PC[giorno,titolo]*(1-dist[giorno-lag,titolo])
                            assert O[giorno,titolo]>lim and not (0<L[giorno,titolo]<=lim)
            assert k==len(f) and errore<1e-6
            for n in (34,82):
                start=mesi[-1-n]
                a=v[start:]
                anni=(d[-1]-d[start]).days/365.2425
                co=table.loc[(scenario,n)]
                vicino([co.CAGR,co.DD,co.iniziale,co.finale,co.ordini,co.stop,co.costi],
                    [crescita(r[scenario][-n:].prod(),anni),100*(1-min(x/y for x,y in zip(a,np.maximum.accumulate(a)))),a[0],a[-1],sum(j>=start),st[j>=start].sum(),fees[j>=start].sum()])
                righe+=1
        x,y=r['base'],r['tutto_1']
        vicino(mese.loc[ind].base,100*(x-1));vicino(mese.loc[ind].ritardo,100*(y-1))
        for n in (34,82):
            anni=(d[-1]-d[mesi[-n-1]]).days/365.2425
            ratio=(y/x)[-n:]
            tre=np.argsort(ratio)[:3]
            contro=y[-n:].copy()
            contro[tre]=x[-n:][tre]
            cc=conc.loc[ind].set_index('mesi').loc[n]
            vicino([cc.scarto_log,cc.tre_log,cc.CAGR_parita_tre,cc.delta_relativo],
                [100*np.log(ratio.prod()),100*np.log(ratio[tre].prod()),crescita(contro.prod(),anni),100*(ratio.prod()-1)])
            assert cc.meglio==(ratio>np.exp(1e-10)).sum() and cc.peggio==(ratio<np.exp(-1e-10)).sum()
            g=[crescita(r[scenario][-n:].prod(),anni) for scenario in lista]
            shap=[sum((g[u+b]-g[u])*(1/3 if u in (0,7-b) else 1/6) for u in range(8) if u&b==0) for b in (1,2,4)]
            au=attr.loc[ind].set_index('mesi').loc[n]
            vicino([au.base,au.ritardo,au.delta,au.mensile,au.intermedio,au.rischio,au.due_sedute],[g[0],g[7],g[7]-g[0],*shap,g[8]])
            if n==34:
                print(m,model,*(d[mesi[-35:-1][tre]].strftime('%Y-%m')),round(100*np.log(ratio[tre].prod())/np.log(ratio.prod()),2))
        u=ev.loc[ind]
        a=d.get_indexer(pd.to_datetime(u.data));b=d.get_indexer(pd.to_datetime(u.seduta_successiva))
        assert np.all(a>=mesi[-35]) and np.all(a+1==b)
        assert np.array_equal(targets[code+'monthly'][a],u.mensile)
print(righe,'righe',confronti,'repliche W07',tot,'movimenti',stop,'stop',giorni,'valori NAV','errore',errore)
