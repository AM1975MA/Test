"""Ricalcolo di tutti gli ordini. Non si sommano esiti di prove locali."""
from impara import *
def case(e,g,fac,rows,mat,annual,omit):
    m=e['m'];mo=e['mo'];full=(g=='FULL')
    a=load(R/f'{m}_{g}_eventi.npz');st=load(P9/f'{m}_{g}_stime.npz')
    fast,py,check=cover(e,g,fac);dt=e['days'][a['h']].astype('datetime64[D]')
    if full:
        ref={**load(R/f'{m}_conto.npz'),**load(R/f'{m}_orizzonti.npz')};paths={}
    for sc in SC:
        results={}
        for tag in NAMES:
            score=st[tag];plan=swapplan(a,score)
            y,o,c=fast(sc,plan)
            assert np.isfinite(y).all() and y.min()>0 and y[0]==10000
            extra={}
            if full:
                if tag in ['Z','RQ']:verify(y,o,ref[sc+tag],ref[sc+tag+'o'])
                else:
                    py(sc,plan,y,o)
                    if sc[0]!='v':check(sc,plan,y,o,c)
                paths[sc+tag]=y;paths[sc+tag+'o']=o
                inv=inventory(e,y,o);assert inv['cash'].min()>=-1.e-6
                extra['incomplete']=exits(e,inv,sc)[0][1]['bloccati'].sum()
            i=o['id'].astype(int);k=o['day'].astype(int);lag,frac,bp,_=S[sc]
            assert e['ok'][k,i].all()
            _,idx=np.unique(k*e['op'].shape[1]+i,return_inverse=True)
            assert (np.bincount(idx,weights=abs(o['qty']))[idx]<=np.floor(frac*np.minimum(e['vol'][k,i],e['med'][k,i]))).all()
            assert not ((o['qty']>0)&((plan[k-lag]==i[:,None])&(c[k-lag,2:]>0)).any(1)).any()
            np.testing.assert_allclose(o['fee'],1+abs(o['price']*o['qty'])*bp/10000,atol=1.e-9,rtol=0.)
            r=monthly(y,mo);results[tag]=r
            def trim(mask):
                ids=np.flatnonzero(mask);u=ids[np.argsort((r-results['Z'])[ids])[:-3]]
                return perf(r[u])-perf(results['Z'][u])
            years=(e['days'][-1]-e['days'][0])/np.timedelta64(1,'D')/365.2425
            v=metric(y,mo);_,age=times(y)
            base=dict(area=m,gruppo=g,scenario=sc,modello=tag)
            rows.append(dict(**base,**v,cagr=100*np.expm1(r.sum()/years),attese=(score>0).sum(),effettive=sum(c[t:b,2:].any() for t,b in zip(a['h'],a['end'])),
                     ordini=len(o),spese=o['fee'].sum(),spese_pb=1.e4*(o['fee']/y[k]).sum(),senza3_22=trim(MASK['ord22']),senza3=trim(MASK['intero']),
                     stallo_intero=(age>=63).sum(),durata_massima=age.max(),**extra))
            if full:
                for yr in range(2020,2027):
                    mask=MASK['a'+str(yr)]
                    u=mo[(yr-2020)*12];end=mo[min(82,(yr-2019)*12)]
                    annual.append(dict(**base,anno=yr,rendimento=perf(r[mask]),stallo=(age[u+1:end+1]>=63).sum(),delta_senza_anno_pp=perf(r[~mask])-perf(results['Z'][~mask])))
                if tag in ['Z','G9','F','S','RQ']:
                    for label,valid in [('senza_due',~np.isin(dt,np.array(['2022-04-04','2022-07-04'],dtype='datetime64[D]'))),('dal2023',dt>=np.datetime64('2023-01-01'))]:
                        take=(score>0)&valid
                        alt,_,_=fast(sc,swapplan(a,take))
                        omit.append(dict(**base,prova=label,rinvii=take.sum(),**metric(alt,mo)))
        if full:
            for origin in ['Z','RQ']:
                for tag in NAMES:
                    if tag==origin or (origin=='RQ' and tag=='Z'):continue
                    mat[m,sc,origin+'_'+tag]=1.e4*(results[tag]-results[origin])
            for origin in ['S','N','P','M','D']:
                mat[m,sc,origin+'_G9']=1.e4*(results['G9']-results[origin])
    if full:np.savez_compressed(P9/f'{m}_conto.npz',**paths)
def output(rows,mat,annual,omit):
    d=tab(rows,'conti_tutti',True);assert len(d)==93*6*len(NAMES)
    full=d[d.gruppo=='FULL']
    tab(full,'conti')
    base=pd.read_csv('g8priv/orizzonti_tutti.csv').query("modello in ['Z','RQ']")
    ix=['area','scenario','gruppo','modello'];key=['finale','calo','stallo','ord22','forti','ordini']
    np.testing.assert_allclose(d[d.modello.isin(['Z','RQ'])].set_index(ix).sort_index()[key],base.set_index(ix).sort_index()[key],rtol=1.e-9,atol=1.e-9)
    pairs=[]
    for (m,sc),q in d[d.gruppo!='FULL'].groupby(['area','scenario']):
        z=q[q.modello=='Z'].set_index('gruppo');assert len(z)==30
        for tag in NAMES[1:]:
            a=q[q.modello==tag].set_index('gruppo')
            ok=(a.finale>z.finale)&(a.forti>=z.forti)&(a.ord22>z.ord22)&(a.stallo<z.stallo)
            pairs.append(dict(area=m,scenario=sc,modello=tag,saldo_med_pct=100*(a.finale/z.finale-1).median(),positivi=(a.finale>z.finale).sum(),ord22_med_pp=(a.ord22-z.ord22).median(),
                 pos22=(a.ord22>z.ord22).sum(),pos13=(a.forti>=z.forti).sum(),meno_stallo=(a.stallo<z.stallo).sum(),tutti=ok.sum(),coppie=ok.groupby(ok.index.str[:2]).all().sum()))
    tab(pairs,'meta');tab(omit,'rimozioni')
    a=tab(annual,'anni_tutti',True)
    tab(a[a.scenario.isin(['c1','c2'])&a.modello.isin(['Z','RQ','G9','F','S'])],'anni')
    vals=[]
    for block in (3,6,12):
        stats=bands(np.stack(list(mat.values()),axis=1),block)
        for i,(m,sc,pair) in enumerate(mat):
            vals.append(dict(area=m,scenario=sc,confronto=pair,blocco=block,media_pb=stats[0][i],inf=stats[1][i],sup=stats[2][i],p=stats[3][i]))
    b=tab(vals,'bande_tutte',True);tab(b[b.blocco==6],'bande')
def main():
    configure();fac=factories();rows=[];mat={};annual=[];omit=[];start=time.time()
    for m in AREAS:
        e=area(m)
        for g in G:
            case(e,g,fac,rows,mat,annual,omit)
            if g in ['FULL','15B']:print(m,g,round(time.time()-start,1),flush=True)
    output(rows,mat,annual,omit)
if __name__=='__main__':main()
