from common3 import *
def ordered(v,score,ids,w,groups):
    j=v['j'];n=len(j)
    r=np.lexsort((j,-score));mom=np.lexsort((j,-v['X'][:,2]))
    fav=[]
    for a,b in zip(ids,w):
        if b<=0 or a>=len(groups):continue
        one=np.flatnonzero(groups[j]==groups[a])
        if len(one) and one[0] not in fav:fav.append(one[0])
    order=np.r_[np.array(fav,dtype=int),r[~np.isin(r,np.array(fav,dtype=int))]]
    assert len(order)==n
    return {'A':order,'R':r,'M':mom},len(fav)
def axis(n):
    v=-np.log(np.arange(1,n+1,dtype=float))
    return (v-v.mean())/max(v.std(),1.e-12)
def history(a,weeks,ids,w,groups,stop=None):
    A,B,C=[np.array(z) for z in zip(*[basis(v) for v in a])]
    states=np.stack([q['state'] for q in a]);ex=np.array([v['b'] for v in a])
    errors=np.full((len(a),len(L)),np.nan)
    slope={k:np.full(len(a),np.nan) for k in 'ARM'}
    for h,v in enumerate(a):
        t=v['t']
        ii=np.flatnonzero(ex<=t)
        if len(ii)<4:continue
        assert ii.max()<h
        probs=reg(weeks[weeks[:,0]<t,1:],states[np.r_[ii,h]])[0]
        W=1+probs[:-1]@probs[-1]
        loss=errors[ii];known=np.isfinite(loss).all(1)
        lam=np.argmin(loss[known].sum(0)) if known.any() else len(L)-1
        coef=train(A[ii],B[ii],W);scores=v['X']@coef[lam]
        orders,nfav=ordered(v,scores,ids[t],w[t],groups)
        stats={}
        for k,r in orders.items():
            b=slope[k][ii];b=b[np.isfinite(b)]
            mean=b.mean() if len(b) else 0.
            se2=b.var(ddof=1)/len(b) if len(b)>1 else 0.
            edge=max(0.,mean)*mean**2/max(mean**2+se2,1.e-30)
            stats[k]=(len(b),mean,se2,edge)
        yield h,orders,nfav,stats,scores
        if t==stop:return
        for k,r in orders.items():
            slope[k][h]=axis(v['n'])@v['r'][r]/(100*v['n'])
        errors[h]=(coef@A[h]*coef).sum(1)-2*(coef@B[h])+C[h]
def single(j,X,prices,med,cash,prev,params):
    n=len(j);N=np.arange(1,n+1)
    prof=np.cumsum(axis(n))/N
    price=prices[j]
    # Ogni prefisso viene esaminato. Ultimo titolo acquistabile a quote intere.
    ok=(np.maximum.accumulate(price)*N<=.95*cash)&(np.minimum.accumulate(med[j])>=10)
    assert ok[0] and np.isfinite(price).all()
    # Esposizione equiponderata. La capienza residua e gli arrotondamenti sono gestiti dal simulatore.
    rv=X[:,j];rr=rv-rv.mean(0)
    cum=rr.cumsum(1)/N
    var=np.sum(cum*cum,0)*21/(len(cum)-1)
    vols=np.sqrt((rr**2).sum(0)*21/(len(rr)-1))
    # Costo per cambiare il piano mensile precedente, incluse uscite anche fuori dalla lista.
    delta=np.full(n,1.+sum(prev.values()))
    tickets=N+len(prev)
    for i,ident in enumerate(j):
        if ident not in prev:continue
        weight=prev[ident]
        delta[i:]-=2*np.minimum(weight,1/N[i:])
        tickets[i:]-=1+(np.abs(weight-1/N[i:])<1.e-12).astype(int)
    fees=.0015*np.maximum(delta,0.)+tickets/cash
    count,mu,s2,b=params
    gain=prof*b;err=s2*prof**2
    utility=gain-.5*(var+err)-fees
    k=int(np.argmax(np.where(ok,utility,-np.inf)))+1
    vec=vols[:k];iv=1/np.maximum(vec,1.e-10);iv/=iv.sum()
    # Inverso della varianza standardizzata del paniere, espressa in scommesse indipendenti.
    z=rr[:,:k];zs=z/np.maximum(np.linalg.norm(z,axis=0),1.e-10)
    div=1/max(1.e-12,np.square(zs.mean(1)).sum())
    curve=np.stack([ok,gain,var,err,fees,utility],axis=1)
    return k,iv,div,curve
def compute(item):
    g=item;tag=key(m,g)
    weeks,a=read(m,g);ids,w,q=zplans(m,g)
    dates_=cal[cal.gruppo==g].sort_values('mese')
    prev={k:{} for k in 'ARM'};last=False
    namesfile={};dec=[];records=[];tests=[]
    with np.load(P/'previsioni'/f'{tag}.npz') as ar:
        for h,orders,nfav,stats,scores in history(a,weeks,ids,w,groups):
            v=a[h];t=v['t'];i=t+1
            if i<mo[0]:continue
            u=len(dec)//3
            assert mo[u]==i
            md=dates_.iloc[u];month=md.mese;flag=bool(md.stallo)
            assert md.vigilia==d[t].date()
            np.testing.assert_array_equal(ar[f'{t}_ids'],v['j'])
            np.testing.assert_allclose(scores,ar[f'{t}_score'][:,0],rtol=0,atol=1.e-10)
            np.testing.assert_array_equal(ar[f'{t}_R'],v['j'][orders['R'][:2]])
            use=rets[t-62:t+1]
            assert len(use)==63
            varargs=e['pc'][i],e['med'][i],10000*fx[t]
            for k,ix in orders.items():
                j=v['j'][ix]
                if not last:prev[k]={int(z):float(b) for z,b in zip(ids[t-1],w[t-1]) if b>0 and z<len(groups)}
                n,inv,effective,curve=single(j,use,*varargs,prev[k],stats[k])
                pass2=min(2,len(j));s2=curve[pass2-1,2]**.5;sK=curve[n-1,2]**.5
                small=min(s2,sK);scale=small/sK if sK>0 else 1.;scale2=small/s2 if s2>0 else 1.
                record=dict(area=m,gruppo=g,mese=month,periodo=md.periodo,stallo=int(flag),regola=k,candidati=len(j),ammissibili=int(curve[:,0].sum()),K=n,
                    effettivi=effective,vol=100*sK,vol2=100*s2,scala=scale,scala2=scale2,favoriti=nfav,
                    mesi=stats[k][0],pendenza=stats[k][1]*100,errore=stats[k][2]**.5*100,stima=100*stats[k][3],
                    costo_stimato=curve[n-1,4]*100,utilita=curve[n-1,5]*100)
                dec.append(record)
                prefix=f'{u}_{k}_'
                for label,x in [('ids',j),('frontiera',curve),('inversi',inv),('K',n),('scale',[scale,scale2])]:
                    namesfile[prefix+label]=x
                prev[k]={int(a):1/n for a in j[:n]}
                if g=='FULL' or k=='A':
                    records.extend([(m,g,month,k,rr+1,int(p)) for rr,p in enumerate(j[:n])])
            last=flag
    assert len(dec)==174
    np.savez_compressed(D/'segnali'/f'{tag}.npz',**namesfile)
    # Prefissi troncati e sostituzione di tutti gli esiti non ancora osservabili.
    for u in ([0,17,35,57] if g=='FULL' else [35]):
        t=mo[u]-1
        small=[{**v,'r':np.full(v['n'],777.),'y':np.full(v['n'],11.)} if v['b']>t else v for v in a if v['t']<=t]
        h,o,f,stats,sc=list(history(small,weeks[weeks[:,0]<=t],ids[:t+1],w[:t+1],groups,t))[-1]
        for j,k in enumerate('ARM'):
            np.testing.assert_array_equal(small[h]['j'][o[k]],namesfile[f'{u}_{k}_ids'])
            assert stats[k][3]*100==dec[3*u+j]['stima']
        tests.append(dict(area=m,gruppo=g,data=d[t].date(),ordinamenti=3,errori=0))
    return dec,records,tests
if __name__=='__main__':
    (D/'segnali').mkdir(exist_ok=True)
    full=pd.read_parquet(D/'date.parquet')
    decisions=[];details=[];checks=[]
    for m in AREAS:
        e,d,names,fx=loadmk(m);mo=e['mo'][24:]
        c,div,turn,uni=inputs(m,d,names)
        groups=uni.gruppo17.to_numpy()
        rets=np.zeros_like(c,dtype=float)
        rets[1:]=np.nan_to_num((c[1:]+div[1:])/c[:-1]-1)
        cal=full[full.area==m]
        for x,y,z in poolrun(compute,G,6):
            decisions+=x;details+=y;checks+=z
        print(m,'ok',flush=True)
        del c,div,turn,e,rets
    dec=pd.DataFrame(decisions);dec.to_parquet(D/'decisioni.parquet',index=False)
    pd.DataFrame(details,columns=['area','gruppo','mese','regola','rango','id']).to_parquet(D/'strumenti.parquet',index=False)
    save3(checks,'prefissi')
    save3(dec.query("gruppo=='FULL'"),'numeri')
    sel=dec[dec.stallo==1].copy()
    sel['campione']=np.where(sel.gruppo=='FULL','intero','meta')
    su=sel.groupby(['area','campione','periodo','regola']).agg(mesi=('K','size'),uno=('K',lambda s:(s==1).sum()),due=('K',lambda s:(s==2).sum()),oltre=('K',lambda s:(s>2).sum()),massimo=('K','max'),media=('K','mean'),mediana=('K','median'),effettivi=('effettivi','mean'),vol=('vol','mean'),vol2=('vol2','mean'),storia=('mesi','min')).reset_index()
    save3(su,'quanti')
    print(su.query("periodo=='2022-24' and regola=='A'").round(3).to_string(index=False))
