from modelli import *
def prefisso(job):
    m,cut=job
    days,names,cl,op,vol=prezzi(m);s=days.searchsorted(cut,side='right')
    x=rose(); g=x[(x.market==m)&(x.date<=cut)];i=days.get_indexer(g.date)-1;j=names.get_indexer(g.ticker)
    ids=np.unique(j);j0=pd.Index(ids).get_indexer(j)
    # Ricalcola tutte le nuove caratteristiche sui soli titoli passati, azzerando le cache
    close=cl[:s,ids].copy()
    a=features(assi(close),i,j0)
    full=cl[:,ids].copy();full[s:]=np.where(np.arange(len(full)-s)[:,None]%2==0,1e9,1.e-5)
    b=features(assi(full),i,j0)
    dev=0;cells=0
    with np.load(O/'segnali.npz') as z:
        for k in a:
            error=max(abs(a[k]-b[k]).max(),abs(a[k]-z[k][g.index]).max())
            cells+=a[k].size;dev=max(dev,error)
        assert np.array_equal(qcode(g),z['Q'][g.index])
    assert dev<1.e-8,(m,cut,dev)
    for h in HS:
        v=labels(g,days,names,op,vol,h)
        # maturità in ogni prefisso confrontata senza forzare l'ultima finestra
        k=days.get_indexer(v.end);u=(k>=0)&(k<s)&v.valid.to_numpy()
        yy=op[:s][k[u],j[u]]/op[:s][i[u]+1,j[u]]-1
        np.testing.assert_array_equal(yy,v.ret.to_numpy()[u])
    return dict(market=m,cut=cut,origins=len(g),cells=cells,max_abs=dev)
def verify():
    dates=pd.to_datetime(['2024-06-14','2025-06-30'])
    jobs=[]
    for m in M:
        days=prezzi(m)[0]
        jobs.extend((m,c) for c in list(dates)+[days[days.year==year][0] for year in range(2022,2027)])
    with ProcessPoolExecutor(max_workers=4) as pool:
        out=pd.DataFrame(pool.map(prefisso,jobs))
    print(out.to_string(index=False),flush=True);save(out,'prefissi.csv')
    # Controllo indipendente della firma degli stati
    pts=np.array([[1,1,1],[1,1,-1],[1,-1,1],[1,-1,-1],[-1,-1,-1],[-1,-1,1],[-1,1,-1],[-1,1,1],[0.,-1,1]])
    assert np.array_equal(stato(*pts.T),[1,2,3,4,5,6,7,8,0])
    # Ricalcolo delle previsioni con training troncato e ordinato di nuovo in due trimestri
    pr=pd.read_csv(O/'previsioni.csv.gz',parse_dates=['date','cut','latest'],dtype={'h':str},float_precision='round_trip')
    sv=pd.read_csv(O/'esiti.csv.gz',parse_dates=['date','end'],dtype={'h':str},float_precision='round_trip')
    out=[]
    for cut in dates:
        q=cut.to_period('Q').start_time
        for h in HS:
            tab=sv[sv.h==h].reset_index(drop=True); tab=tab[tab.date<=cut].copy()
            train=tab[(tab.end<q)&tab.valid];test=tab[tab.date>=q]
            w=1/(3*train.groupby('market').date.transform('nunique')*train.groupby(G).date.transform('size'))
            stored=pr[(pr.h==h)&(pr.date>=q)&(pr.date<=cut)]
            assert (test[K].to_numpy()==stored[K].to_numpy()).all()
            assert (stored.latest==train.end.max()).all() and (stored.latest<stored.cut).all()
            for model in ['Q',*PRIM,'Rob2']:
                X=mat('Q') if model=='Q' else np.column_stack((mat('Q'),mat(model)))
                p,_=pred(X[train.index],X[test.index],train.ret.to_numpy(),w.to_numpy(),SEED)
                err=abs(stored[model].to_numpy()-p).max()
                assert err<1.e-12
                out.append(dict(cut=cut,h=h,model=model,n=len(p),maxabs=err))
    save(pd.DataFrame(out),'rifit.csv')
    # Parità di Brier ricalcolata dal dettaglio
    mon=pd.read_csv(O/'mesi.csv').month
    check=pd.read_csv(O/'intervalli.csv',dtype={'h':str}).query('block==6 and family=="primary"')
    for r in check.itertuples():
        z=pr[(pr.market==r.market)&(pr.h==r.h)&pr.valid&pr.date.dt.strftime('%Y-%m').isin(mon)]
        z=z[z.position>0] if r.scope=='ORIG' else z[z.slot.notna()]
        y=(z.ret>0).astype(float);delta=((z.Q-y)**2-(z[r.model]-y)**2).mean()
        assert len(z)==len(mon)*(10 if r.scope=='ORIG' else 2) and abs(delta-r.delta)<1.e-12
    print(len(check),'contrasti verificati',flush=True)
if __name__=='__main__':verify()
