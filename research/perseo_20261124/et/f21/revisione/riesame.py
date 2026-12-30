"""Verifica indipendente della selezione annidata e dello stallo in F21.

Gli unici ingressi sono calendari, saldi, piani e stime archiviati. Non
importa componenti della strategia. Eseguire dalla radice con python3 -B.
"""
from pathlib import Path
from contextlib import ExitStack
from math import fsum, log, prod
import csv, sys
import numpy as np

assert __debug__
AREE=('TR','USA','EU')
GRUPPI=['FULL']+[f'{i:02}{l}' for i in range(1,16) for l in 'AB']
SCENARI=('c1','c2','s1','s2')
REGOLE='SMFCTVAP'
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

def stima(mo,capital,age,policy):
    """Un solo mese di uscita per volta, indici di maturazione espliciti."""
    options='SMF' if policy=='C' else 'gSCTV'
    last=-1
    selected=[]; scores=[]; sample=[]
    for t,first in enumerate(mo[:-1]):
        while last+1<t and first-mo[last+2]>=5:
            last+=1
        js=range(max(0,last-29),last+1)
        sample.append(len(js))
        if len(js)<12:
            selected.append(0)
            scores.append([np.nan]*len(options))
            continue
        def state(j):
            return mo[j]>0 and age['g'][mo[j]-1]>=63
        def utility(k,j):
            a,b=mo[j],mo[j+1]
            r=log(capital[k][b]/capital[k][a])
            if policy=='A': return r
            factor=capital['g'][b]/capital['g'][a]
            if factor>=1.10: r_penalty=max(log(factor)-r,0.)
            else: r_penalty=0.
            return r-2*max(0.,-.03-r)-r_penalty-(.005 if age[k][b]>=63 else 0.)
        assert mo[last+1]+5<=first
        weights=[(2. if state(j)==state(t) else 1.)*pow(.5,(last-j)/12.) for j in js]
        vals=[fsum(w*utility(k,j) for w,j in zip(weights,js))/fsum(weights) for k in options]
        top=max(vals)
        selected.append(next(i for i,v in enumerate(vals) if top-v<=1.e-12))
        scores.append(vals)
    return np.array(selected),np.array(scores),np.array(sample)

def verifica(market,group,scenario,mo,v,age,decisions,plans,original):
    key=f'{group}_{scenario}_'
    record=dict(area=market,scenario=scenario,gruppo='catalogo' if group=='FULL' else 'metà',
                conti=1,scelte=0,stimate=0,stime=0,scarto=0.,scelte_diverse=0,piani_diversi=0)
    rows={}; picks={}
    for policy in 'CAP':
        name=key+policy
        choose,values,sample=stima(mo,v,age,policy)
        picks[policy]=choose
        record['scelte']+=len(choose)
        record['stimate']+=int((sample>=12).sum())
        record['stime']+=int(np.isfinite(values).sum())
        actual=decisions[name+'_score']
        np.testing.assert_array_equal(decisions[name+'_nobs'],sample,err_msg=name)
        np.testing.assert_allclose(actual,values,atol=1.e-12,rtol=0.,equal_nan=True,err_msg=name)
        record['scarto']=max(record['scarto'],float(np.nanmax(abs(actual-values))))
        record['scelte_diverse']+=int((decisions[name+'_pick']!=choose).sum())
        np.testing.assert_array_equal(decisions[name+'_pick'],choose,err_msg=name)
    # I piani si valutano sul giorno h, prima del ritardo di esecuzione.
    # Per l'ultima osservazione si controlla solo il periodo operativo.
    months=np.repeat(np.arange(len(mo)-1),np.diff(mo))
    for k in REGOLE:
        rows[k]={suffix:plans[key+k+'_'+suffix][:-1] for suffix in ('w','cap','stile')}
    rows['g']={'w':original[group+'_Z_w'][:-1],'cap':np.ones(len(months)),
               'stile':np.zeros(len(months))}
    for k,num in zip('SMFCTV',(1,2,2,2,3,4)):
        assert np.all(rows[k]['stile']==num),(key,k)
    for k,lim in zip('SMF',(1.,.65,.4)):
        assert np.allclose(rows[k]['cap'],lim,atol=1.e-12,rtol=0.),(key,k)
    for k in 'TV':
        np.testing.assert_array_equal(rows[k]['cap'],rows['C']['cap'],err_msg=key+k)
    for policy,options in zip('CAP',('SMF','gSCTV','gSCTV')):
        for suffix,got in rows[policy].items():
            if suffix=='stile' and policy=='C':continue
            for i,arm in enumerate(options):
                chosen=picks[policy][months]==i
                wanted=rows[arm][suffix][chosen]
                record['piani_diversi']+=int(np.count_nonzero(got[chosen]!=wanted))
                np.testing.assert_array_equal(got[chosen],wanted,err_msg=key+policy+'_'+suffix+' via '+arm)
    for tag,a,b in [('36',24,60),('82',0,82)]:
        stateg=np.array([p>0 and age['g'][p-1]>=63 for p in mo[a:b]])
        different=picks['P'][a:b]!=picks['A'][a:b]
        record['mesi'+tag]=b-a
        record['stallo_g'+tag]=int(stateg.sum())
        record['P_A_diverse'+tag]=int(different.sum())
        record['diverse_stallo'+tag]=int((stateg & different).sum())
        for policy,options in zip('CP',('SMF','gSCTV')):
            for i,sym in enumerate(options):
                record[policy+'_sceglie_'+sym+tag]=int((picks[policy][a:b]==i).sum())
    return record

def misure(mo,v,ages,f):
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
        return 100*(min(v[i]/v[pos[np.searchsorted(pos,i,side='right')-1]] for i in range(a+1,b+1))-1.)
    x=np.arange(len(monthly))
    normal=(x>=24)&(x<47)&~f
    within=f&(x>=24)&(x<60)
    # Massimo calo locale indipendente dall'ultimo massimo del 2020–21.
    peak=path[0];worst=0.
    for val in path:
        peak=max(peak,val)
        worst=min(worst,val/peak-1.)
    return dict(sedute=b-a,ord_n=int(normal.sum()),forti_n=int(f.sum()),forti36_n=int(within.sum()),
                stallo=int((obs>=63).sum()),locale=int((local>=63).sum()),
                giorni42=int((obs>=42).sum()),giorni84=int((obs>=84).sum()),
                stallo_altra_fine=int((ages[a:b]>=63).sum()),massima_eta=int(obs.max()),
                calo36=100*worst,calo_storico36=depth(ages),r36=100*(path[-1]/path[0]-1.),
                ordinari=ret(normal),forti=ret(f),sopra=int((monthly[f]>=1.1-1.e-12).sum()),
                forti36=ret(within),sopra36=int((monthly[within]>=1.1-1.e-12).sum()))

def verifica_obiettivi(ref,values):
    cond=dict(riduce21=ref['stallo']-values['stallo']>=21,
              recupera2=values['ordinari']>=ref['ordinari']+2.-EPS,
              tiene_calo_storico36=values['calo_storico36']>=ref['calo_storico36']-EPS,
              tiene_r36=values['r36']>=ref['r36']-EPS,
              tiene_forti=values['forti']>=ref['forti']-EPS,
              tiene_n=values['sopra']>=ref['sopra'])
    joint=all(cond.values())
    cond.update(tutti6=joint,
                tiene_forti36=values['forti36']>=ref['forti36']-EPS and values['sopra36']>=ref['sopra36'],
                riduce_locale=ref['locale']-values['locale']>=21,
                riduce42=ref['giorni42']-values['giorni42']>=21,
                riduce84=ref['giorni84']-values['giorni84']>=21,
                tiene_calo36=values['calo36']>=ref['calo36']-EPS)
    return {k:int(val) for k,val in cond.items()}

def area(m):
    reports={};targets={};counts={}
    with ExitStack() as stack:
        def load(source,tag):
            return stack.enter_context(np.load(f'{source}/{m}_{tag}.npz'))
        old=load('sim3','nav')
        plans=load('sim21','piani')
        decisions=load('sim21','scelte')
        nav=load('sim21','nav')
        original=load('sim13r','piani')
        z0=load('sim13r','nav'); g0=load('sim17r','nav')
        days=old['days']
        for z in [nav,z0,g0]:np.testing.assert_array_equal(z['days'],days)
        assert np.all(np.diff(days)>np.timedelta64(0,'D'))
        names,mo=np.unique(days.astype('datetime64[M]'),return_index=True)
        np.testing.assert_array_equal(names,np.arange('2020-01','2026-12',dtype='datetime64[M]'))
        assert mo[-1]==len(days)-1
        for group in GRUPPI:
            h=old[f'lungo_{group}_c1_H'][mo]
            strong=h[1:]/h[:-1]>=1.1
            for sc in SCENARI:
                key=f'lungo_{group}_{sc}_'
                v={k:nav[key+k] for k in 'Zg'+REGOLE}
                np.testing.assert_array_equal(v['Z'],z0[key+'Z'])
                np.testing.assert_array_equal(v['g'],g0[key+'g'])
                age={k:distanza(series) for k,series in v.items()}
                if sc[0]=='c':
                    row=verifica(m,group,sc,mo,v,age,decisions,plans,original)
                    tag=(sc,row['gruppo'])
                    if tag not in reports:reports[tag]=row
                    else:
                        oldrow=reports[tag]
                        for col,val in row.items():
                            if isinstance(val,str):continue
                            oldrow[col]=max(val,oldrow[col]) if col=='scarto' else oldrow[col]+val
                ref=misure(mo,v['Z'],age['Z'],strong)
                for k,series in v.items():
                    val=misure(mo,series,age[k],strong)
                    metrics=verifica_obiettivi(ref,val)
                    if group=='FULL':
                        targets[sc,k]=dict(area=m,scenario=sc,regola=k,**val,**metrics)
                        counts[sc,k]={c+'_30':0 for c in metrics}
                    else:
                        for c,passed in metrics.items():counts[sc,k][c+'_30']+=passed
    for tag,row in targets.items():row.update(counts[tag])
    return list(reports.values()),list(targets.values())

def save(rows,name):
    with (DEST/name).open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys(),lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:f'{v:.12g}' if isinstance(v,float) else v for k,v in row.items()})

def run(markets=AREE,before=lambda m:None):
    reports=[];targets=[]
    for m in markets:
        before(m)
        a,b=area(m)
        reports.extend(a);targets.extend(b)
        print(m,'scelte',sum(x['scelte'] for x in a),'errore massimo',max(x['scarto'] for x in a),flush=True)
        print([x for x in b if x['scenario']=='c1' and x['regola'] in 'ZP'],flush=True)
    if tuple(markets)==AREE:
        assert len(reports)==12 and len(targets)==120
        save(reports,'scelte.csv');save(targets,'stallo.csv')

if __name__=='__main__':
    args=sys.argv[1:]
    assert all(x in AREE for x in args)
    run(args or AREE)
