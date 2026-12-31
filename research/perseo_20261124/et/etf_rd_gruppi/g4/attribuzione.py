"""Scomposizione in rendimenti e ricostruzione delle 82 uscite ipotetiche."""
from motore import *
from collections import defaultdict,deque
def inventory(e,y,o):
    k=o['day'].astype(int);j=o['id'].astype(int);p=o['price'];qty=o['qty']
    n=len(y);op=e['op'];div=e['div']
    names,u=np.unique(j,return_inverse=True)
    lots=np.zeros((n,len(names)))
    np.add.at(lots,(k+1,u),qty);np.cumsum(lots,axis=0,out=lots)
    assert lots.min()>=0
    fee=np.bincount(k,weights=o['fee'],minlength=n)
    adjust=np.bincount(k,weights=qty*(op[k,j]-p),minlength=n)
    cash=y[0]-np.r_[0,np.cumsum(fee+np.bincount(k,weights=qty*p,minlength=n))[:-1]]
    rights=np.cumsum((div[:,names]*lots).sum(1));mv=op[:,names]*lots
    np.testing.assert_allclose(cash+rights+mv.sum(1),y,rtol=0,atol=2.e-7)
    gross=((np.diff(op[:,names],axis=0)+div[1:,names])*lots[1:]).sum(1)
    rets=np.column_stack([gross,adjust[:-1],-fee[:-1]])/y[:-1,None]
    np.testing.assert_allclose(rets.sum(1),np.diff(y)/y[:-1],rtol=0,atol=1.e-12)
    return dict(names=names,lots=lots,cash=cash,rights=rights,rets=rets,mv=mv)
def mapping(e,a,sc,vw):
    # All'acquisto ogni lotto eredita il titolare del piano all'origine dell'ordine.
    T=e['op'];D=e['div'];ok=e['ok'];N=len(T);events=a['ev'];lab=a['label'];lag=S[sc][0]
    y=a[sc+'W'];o=a[sc+'Wo'];arr=np.zeros((len(events),N-1));arr2=np.zeros(N-1)
    source={};book=defaultdict(deque);missing=0
    bought=np.zeros(len(events));nmap=0
    for j,row in enumerate(events):
        r,c=np.where(lab==j)
        for t in r:source[t,int(row[6])]=j
    def add(i,d,qty,start,end):
        nonlocal missing,nmap
        if i<0 or end<=start:return
        j=int(events[i,1]);k=np.arange(start,end);nmap+=len(k)
        missing+=int((~(ok[k,d]&ok[k,j]&ok[k+1,d]&ok[k+1,j])).sum())
        gap=(T[k+1,d]+D[k+1,d])/T[k,d]-(T[k+1,j]+D[k+1,j])/T[k,j]
        arr[i,k]+=gap*qty*T[k,d]/y[k]
    for x in o:
        k=int(x['day']);d=int(x['id']);q=x['qty']
        if q>0:
            i=source.get((k-lag,d),-1)
            if i>=0:bought[i]+=q*x['price']
            book[d].append([i,q,k])
        else:
            while q<0:
                i,z,start=book[d][0];r=min(-q,z);add(i,d,r,start,k);q+=r
                if r==z:book[d].popleft()
                else:book[d][0][1]-=r
    for d,queue in book.items():
        for i,z,start in queue:add(i,d,z,start,N-1)
    # Sensibilità con attribuzione solo sulle sedute in cui la proposta è attiva.
    for (t,d),i in source.items():
        k=t+lag
        if k>=N-1:continue
        j=int(events[i,1]);pos=np.searchsorted(vw['names'],d)
        if pos==len(vw['names']) or vw['names'][pos]!=d:continue
        q=vw['lots'][k+1,pos]
        arr2[k]+=q*T[k,d]/y[k]*((T[k+1,d]+D[k+1,d])/T[k,d]-(T[k+1,j]+D[k+1,j])/T[k,j])
    return arr,bought,arr2,missing,nmap
def decomposition(e,a,sc,az,aw,detail):
    z=a[sc+'Z'];w=a[sc+'W'];rz=np.diff(z)/z[:-1];rw=np.diff(w)/w[:-1]
    # Rapporto logaritmico tra i due patrimoni, identità esatta giorno per giorno.
    K=np.divide(np.log1p(rw)-np.log1p(rz),rw-rz,out=1/(1+rz),where=abs(rw-rz)>1e-10)
    r=aw['rets']-az['rets']
    ev,bought,alt,mis,nmap=mapping(e,a,sc,aw)
    dif=ev.sum(0)
    by=100*np.column_stack([dif,r[:,0]-dif,r[:,1],r[:,2]])*K[:,None]
    mo=e['mo']
    mat=np.add.reduceat(by,mo[:-1],axis=0);secondary=100*np.add.reduceat(alt*K,mo[:-1])
    expected=100*(monthly(w,mo)-monthly(z,mo))
    np.testing.assert_allclose(mat.sum(1),expected,rtol=0,atol=1.e-8)
    for i,amt in enumerate(bought):detail.append(dict(area=e['m'],scenario=sc,event=i,comprato=int(amt>0),identita_log=100*(ev[i]*K).sum()))
    return mat,secondary,mis,nmap
def exits(e,inv,sc):
    # Cinque aperture indipendenti per ogni ciclo. Prima delle operazioni del giorno.
    _,particip,bp,_=S[sc];mo=e['mo'];end=mo[1:];start=end-4
    idx=inv['names'];p=e['op']
    t=start[:,None]+np.arange(5)
    px=p[t[:,:,None],idx];dv=e['div'][t[:,:,None],idx]
    obs=e['ok'][t[:,:,None],idx]
    offered=np.fmin(e['med'][t[:,:,None],idx],e['vol'][t[:,:,None],idx])
    can=obs&np.isfinite(e['med'][t[:,:,None],idx])&np.isfinite(e['vol'][t[:,:,None],idx])&(offered>0)
    pre=inv['lots'][start,None,:]
    rows=[]
    for typ,cap in [('originale',particip),('1pct',.01)]:
        available=np.where(can,np.floor(cap*offered),0.)
        remaining=np.maximum(0,pre-available.cumsum(axis=1))
        before=np.concatenate([pre,remaining[:,:-1]],axis=1)
        qty=before-remaining
        cash=inv['cash'][start]+((1-bp/10000.)*qty*px-(qty>0)).sum((1,2))
        rights=inv['rights'][start]+(before[:,1:]*dv[:,1:]).sum((1,2))
        rest=(remaining[:,-1]*px[:,-1]).sum(1)
        total=cash+rights+rest
        assert min(cash)>=-1.e-6 and min(total)>0
        rows.append((typ,dict(cassa=cash,diritti=rights,residuo=rest,totale=total,residuo_pct=100*rest/total,
                          mancanti=((before>0)&~obs).sum((1,2)),bloccati=(rest>0).astype(int))))
    return rows
def results(gs=G):
    exit_summary=[];attr=[];attrmonthly=[];detail=[];summary=[];checks=[];cashpair=[]
    for m in ['TR','USA','EU']:
        e=area(m)
        for g in gs:
            a=load(path(m,g));mo=e['mo'];full=g=='FULL';paired={}
            for sc in S:
                key=dict(area=m,gruppo=g,scenario=sc)
                z=a[sc+'Z'];w=a[sc+'W'];r=monthly(w,mo)-monthly(z,mo)
                unlimited=monthly(a[sc+'Wn'],mo)-monthly(a[sc+'Zn'],mo)
                np.testing.assert_allclose(r.sum(),np.log(w[-1]/z[-1]),atol=1e-10)
                cases={}
                for rule,y in [('Z',z),('W',w)]:
                    inv=inventory(e,y,a[sc+rule+'o']);cases[rule]=inv
                    for typ,d in exits(e,inv,sc):
                        paired[sc,rule,typ]=d
                        exit_summary.append(dict(**key,regola=rule,limite=typ,cicli=len(d['totale']),incomplete=d['bloccati'].sum(),
                            residuo_medio_pct=d['residuo_pct'].mean(),residuo_massimo_pct=d['residuo_pct'].max(),
                            mancanti=d['mancanti'].sum(),**{'finale_'+col:d[col][-1] for col in ['cassa','diritti','residuo','totale']}))
                        if full:
                            for ix in range(82):cashpair.append(dict(**key,regola=rule,limite=typ,mese=ix+1,**{k:v[ix] for k,v in d.items()}))
                if full:
                    mat,sec,mis,nmap=decomposition(e,a,sc,cases['Z'],cases['W'],detail)
                    for i in range(82):
                        attrmonthly.append(dict(**key,mese=str(e['days'][mo[i]])[:7],totale=100*r[i],senza_tetto=100*unlimited[i],effetto_tetto=100*(r[i]-unlimited[i]),
                            identita=mat[i,0],esposizione=mat[i,1],scarto=mat[i,2],oneri=mat[i,3]))
                for per,ix in MASK.items():
                    if not full and per not in ('intero','ord22','forti','triennio'):continue
                    log=100*r[ix].sum();free=100*unlimited[ix].sum()
                    row=dict(**key,periodo=per,Z=perf(monthly(z,mo)[ix]),W=perf(monthly(w,mo)[ix]),relativo=perf(r[ix]),totale=log,senza_tetto=free,effetto_tetto=log-free)
                    for rule in 'ZW':
                        dr=paired[sc,rule,'1pct'];row['residuo_'+rule]=dr['residuo_pct'][ix].mean();row['incomplete_'+rule]=dr['bloccati'][ix].sum()
                    summary.append(row)
                    if full:
                        cols=mat[ix].sum(0)
                        attr.append(dict(**row,identita=cols[0],esposizione=cols[1],scarto=cols[2],oneri=cols[3],solo_attiva=sec[ix].sum(),
                             taglia5=perf((monthly(a[sc+'Wp'],mo)-monthly(a[sc+'Zp'],mo))[ix]),taglia20=perf((monthly(a[sc+'Wg'],mo)-monthly(a[sc+'Zg'],mo))[ix]),
                             lotti_sedute=nmap if per=='intero' else np.nan,assenze=mis if per=='intero' else np.nan))
            ss=a['stats'];checks.append(dict(area=m,gruppo=g,conti=len(ss),saldi=ss[:,0].sum(),ordini=ss[:,1].sum(),errore=ss[:,2].max(),cassa_min=ss[:,3].min(),proposte=len(a['ev'])))
            if full:print(m,flush=True)
    x=pd.DataFrame(exit_summary);full=x[x.gruppo=='FULL']
    test=full[full.regola=='Z'].merge(pd.read_csv('g4/controllo_X1.csv'),on=['area','scenario','limite','regola'],suffixes=('','_orig'))
    assert len(test)==24
    for col in ['cicli','incomplete','residuo_medio_pct','residuo_massimo_pct','finale_cassa','finale_diritti','finale_residuo','finale_totale']:
        np.testing.assert_allclose(test[col],test[col+'_orig'],rtol=2e-9,atol=1e-7,err_msg=col)
    save(attr,'attribuzione');save(attrmonthly,'mesi');save(checks,'audit');save(full,'uscite');save(cashpair,'uscite_mensili');save(detail,'identita')
    save(summary,'tutti');save(x,'uscite_tutte')
    if len(gs)>1:
        s=pd.DataFrame(summary);agg=[]
        for (m,sc,p),v in s[s.gruppo!='FULL'].groupby(['area','scenario','periodo']):
            assert len(v)==30
            v=v.sort_values('gruppo')
            agg.append(dict(area=m,scenario=sc,periodo=p,sopra=(v.relativo>1e-7).sum(),pari=(abs(v.relativo)<=1e-7).sum(),
                senza_tetto_sopra=(v.senza_tetto>1e-7).sum(),tetto_favorevole=(v.effetto_tetto>1e-7).sum(),
                coppie_favorevoli=(v.effetto_tetto.values.reshape(15,2)>1e-7).all(1).sum(),mediana_tetto=v.effetto_tetto.median(),mediana_relativo=v.relativo.median(),
                riduce_residuo=(v.residuo_W<v.residuo_Z-1e-8).sum(),riduce_incomplete=(v.incomplete_W<v.incomplete_Z).sum(),
                congiunto=((v.relativo>1e-7)&(v.effetto_tetto>1e-7)&(v.residuo_W<=v.residuo_Z+1e-8)&(v.incomplete_W<=v.incomplete_Z)).sum()))
        save(agg,'panieri')
    print(pd.DataFrame(checks).sum(numeric_only=True))
if __name__=='__main__':results(sys.argv[1:] or G)
