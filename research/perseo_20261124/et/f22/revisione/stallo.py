"""Verifica indipendente dello stallo e degli obiettivi in F22.

Gli unici ingressi sono calendari e saldi archiviati. Non
importa componenti della strategia. Eseguire dalla radice con python3 -B.
"""
from pathlib import Path
from contextlib import ExitStack
from math import prod
import csv, sys
import numpy as np

assert __debug__
AREE=('TR','USA','EU')
GRUPPI=['FULL']+[f'{i:02}{l}' for i in range(1,16) for l in 'AB']
SCENARI=('c1','c2','s1','s2')
REGOLE='MBNFRTQP'
DEST=Path(__file__).parent
EPS=1.e-8

def distanza(v):
    """Età in sedute dall'ultimo massimo inclusi eventuali pareggi."""
    out=np.empty(len(v),np.int32)
    peak=0.
    for i,x in enumerate(v):
        if x>=peak:
            peak,day=x,i
        out[i]=i-day
    return out

def misure(mo,v,ages,f,anni):
    """Saldo iniziale di gennaio escluso solo dal conteggio delle sedute."""
    a,b=mo[24],mo[60]
    path=v[a:b+1]
    obs=ages[a+1:b+1]
    local=distanza(path)[1:]
    monthly=v[mo[1:]]/v[mo[:-1]]
    def ret(index):
        return 100*(prod(monthly[index])-1.)
    def depth(z):
        pos=np.flatnonzero(z==0)
        ii=np.arange(a+1,b+1)
        return 100*(min(v[ii]/v[pos[np.searchsorted(pos,ii,side='right')-1]])-1.)
    x=np.arange(len(monthly))
    normal=(x>=24)&(x<47)&~f
    within=f&(x>=24)&(x<60)
    # Massimo calo locale indipendente dall'ultimo massimo del 2020–21.
    peak=path[0];worst=0.
    for val in path:
        peak=max(peak,val)
        worst=min(worst,val/peak-1.)
    # Per tutta la storia il calo rispetto all'ultimo massimo si calcola anche
    # sulle sedute antecedenti al primo giorno della finestra di 36 mesi.
    picco=v[np.arange(len(v))-ages]
    prof=100*(v/picco-1)
    assert np.isclose(prof[a+1:b+1].min(),depth(ages),atol=1.e-10,rtol=0.)
    return dict(sedute=b-a,ord_n=int(normal.sum()),forti_n=int(f.sum()),forti36_n=int(within.sum()),
                stallo=int((obs>=63).sum()),locale=int((local>=63).sum()),
                giorni42=int((obs>=42).sum()),giorni84=int((obs>=84).sum()),
                stallo_altra_fine=int((ages[a:b]>=63).sum()),massima_eta=int(obs.max()),
                calo36=100*worst,calo_storico36=depth(ages),r36=100*(path[-1]/path[0]-1.),
                ordinari=ret(normal),forti=ret(f),sopra=int((monthly[f]>=1.1-1.e-12).sum()),
                sedute82=len(v)-1,stallo82=int((ages>=63).sum()),giorni42_82=int((ages>=42).sum()),
                giorni84_82=int((ages>=84).sum()),calo82=prof.min(),massima_eta82=ages.max(),
                stallo_fuori=int((ages>=63).sum()-(obs>=63).sum()),
                CAGR=100*((v[-1]/v[0])**(1/anni)-1),r82=100*(v[-1]/v[0]-1),
                senza_forti82=ret(~f),r36_senza_forti=ret((x>=24)&(x<60)&~f),
                r_fuori=ret((x<24)|(x>=60)),saldo_finale=v[-1],
                forti36=ret(within),sopra36=int((monthly[within]>=1.1-1.e-12).sum()))

def verifica_obiettivi(ref,values):
    cond=dict(riduce21=ref['stallo']-values['stallo']>=21,
              recupera2=values['ordinari']>=ref['ordinari']+2.-EPS,
              tiene_calo_storico36=values['calo_storico36']>=ref['calo_storico36']-EPS,
              tiene_r36=values['r36']>=ref['r36']-EPS,
              tiene_forti=values['forti']>=ref['forti']-EPS,
              tiene_n=values['sopra']>=ref['sopra'])
    joint=all(cond.values())
    cond.update(tiene_stallo82=values['stallo82']<=ref['stallo82'],
                tiene_calo82=values['calo82']>=ref['calo82']-EPS,
                tiene_cagr=values['CAGR']>=ref['CAGR']-EPS)
    cond.update(tutti6=joint,tutti9=all(cond.values()),
                tiene_forti36=values['forti36']>=ref['forti36']-EPS and values['sopra36']>=ref['sopra36'],
                riduce_locale=ref['locale']-values['locale']>=21,
                riduce42=ref['giorni42']-values['giorni42']>=21,
                riduce84=ref['giorni84']-values['giorni84']>=21,
                tiene_calo36=values['calo36']>=ref['calo36']-EPS)
    return {k:int(val) for k,val in cond.items()}

def area(m,appendice=False):
    targets={};counts={}
    with ExitStack() as stack:
        def load(source,tag):
            return stack.enter_context(np.load(f'{source}/{m}_{tag}.npz'))
        old=load('sim3','nav')
        nav=load('sim22d' if appendice else 'sim22','nav')
        z0=load('sim13r','nav'); g0=load('sim17r','nav'); p0=load('sim20','nav')
        days=old['days']
        for z in [nav,z0,g0,p0]:np.testing.assert_array_equal(z['days'],days)
        assert np.all(np.diff(days)>np.timedelta64(0,'D'))
        names,mo=np.unique(days.astype('datetime64[M]'),return_index=True)
        np.testing.assert_array_equal(names,np.arange('2020-01','2026-12',dtype='datetime64[M]'))
        assert mo[-1]==len(days)-1
        anni=(days[-1]-days[0])/np.timedelta64(1,'D')/365.2425
        for group in GRUPPI:
            h=old[f'lungo_{group}_c1_H'][mo]
            strong=h[1:]/h[:-1]>=1.1
            for sc in SCENARI:
                key=f'lungo_{group}_{sc}_'
                v={k:nav[key+k] for k in 'Zg'+('P' if appendice else REGOLE)}
                np.testing.assert_array_equal(v['Z'],z0[key+'Z'])
                np.testing.assert_array_equal(v['g'],g0[key+'g'])
                if appendice:v['D']=v.pop('P')
                else:v['p']=p0[key+'P']
                ref=misure(mo,v['Z'],distanza(v['Z']),strong,anni)
                for k,series in v.items():
                    val=misure(mo,series,distanza(series),strong,anni)
                    metrics=verifica_obiettivi(ref,val)
                    if group=='FULL':
                        targets[sc,k]=dict(area=m,scenario=sc,regola=k,**val,**metrics)
                        counts[sc,k]={c+'_30':0 for c in metrics}
                    else:
                        for c,passed in metrics.items():counts[sc,k][c+'_30']+=passed
    for tag,row in targets.items():row.update(counts[tag])
    return list(targets.values())

def save(rows,name):
    with (DEST/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:f'{v:.12g}' if isinstance(v,float) else v for k,v in row.items()})

def run(markets=AREE,before=lambda m:None,appendice=False):
    targets=[]
    for m in markets:
        before(m)
        batch=area(m,appendice)
        targets.extend(batch)
        print(m,[{a:x[a] for a in ('regola','stallo','stallo82','ordinari','r36','calo_storico36','CAGR','calo82','sopra','tutti6_30','tutti9_30')}
                  for x in batch if x['scenario']=='c1' and x['regola'] in 'ZpPD'],flush=True)
    if tuple(markets)==AREE:
        assert len(targets)==(36 if appendice else 132)
        save(targets,'stallo_D.csv' if appendice else 'stallo.csv')

if __name__=='__main__':
    args=[x for x in sys.argv[1:] if x!='--distanza']
    assert all(x in AREE for x in args)
    run(args or AREE,appendice="--distanza" in sys.argv[1:])
