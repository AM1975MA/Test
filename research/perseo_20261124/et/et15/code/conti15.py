from regole import *
keys=['version','market','rule','scenario']
@lru_cache(maxsize=2)
def control(key):
    d=read(D/(key+'_controllo.csv.gz'))
    return {(v,m,r,sc):x.reset_index(drop=True) for (v,m,r,sc),x in d.groupby(keys)}
def validate(key,x):
    f=control('ordini')[key]
    nav=control('serie')[key]
    assert pd.DatetimeIndex(nav.date).equals(x.c.days)
    pd.testing.assert_frame_equal(x.f[['date','ticker','kind']],f[['date','ticker','kind']])
    err=max(np.max(abs(f[k]-x.f[k])) for k in ['notional','price','fee'])
    en=max(abs(nav.nav.to_numpy()-x.nav));ec=max(abs(nav.cash.to_numpy()-x.a['cash']))
    assert max(en,err,ec)<1.e-7,(key,en,err,ec)
    return dict(order_error=err,nav_error=en,cash_error=ec,checked=len(f))
def exits(x):
    d=x.c.days;names=list(x.q['tickers']);N=len(d)
    events=[];after=[o for o in x.ol if o['kind']=='REENTRY']
    def dt(k):return d[k] if k is not None and 0<=k<N else None
    for s in x.st:
        k=s['signal_index'];j=names.index(s['ticker'])
        if k<x.c.start:continue
        r=x.ctrl.log.get((k,j),{}).copy()
        i=next((o['index'] for o in after if o['ticker']==names[j] and o['index']>k),None)
        nx=next((o['signal_index'] for o in x.st if o['ticker']==names[j] and o['signal_index']>k),None)
        assert i is None or (i>=r['release'] and (nx is None or nx>=i))
        lastplan=next((j0 for j0 in np.flatnonzero(x.q['events']) if j0>k),None)
        final=d[-1]
        h={'stop':d[k],'ticker':names[j],'k':k,'j':j,'dist':s['threshold'],'raw':s['raw_price'],'price':s['fill_price'],
           'gap':s['opening_breach'],'same_open':s['opening_breach'] and s['newly_bought_quantity']>1e-14,
           'weight':s['quantity']*x.q['O'][k,j]*10000/x.nav[k],'previous':x.q['PC'][k,j],
           'buy':dt(i),'buy_i':i,'plan':dt(lastplan),'stop2':dt(nx),'nxt_i':nx,
           'within_plan':None if i is None or lastplan is None else i<lastplan,
           'recidive_5':None if i is None or i+5>=N else bool(nx is not None and nx<i+5)}
        for a,b in [('release','allowed'),('decision','check'),('known','input')]:h[b]=dt(r.get(a))
        if i is not None and i+5<N:
            h['nav5']=x.nav[i+5]/x.nav[i]-1
            h['low5']=x.nav[i:i+6].min()/x.nav[i]-1
            if x.q['observed'][i+5,j]:h['ticker5']=x.q['O'][i+5,j]/x.q['O'][i,j]-1
        events.append({**h,**r})
    return events
def job(key):
    v,m,sc=key
    info=[];controls=[];books=[];orders=[];stops=[]
    for r in rules(v):
        x=run(v,m,r,sc)
        tag=dict(version=v,market=m,rule=r,scenario=sc)
        if r in BASES:controls.append(dict(**tag,**validate((v,m,r,sc),x)))
        a=metrics(x);ds=exits(x)
        info.append(dict(**tag,**a,same_open=sum(u['same_open'] for u in ds),delayed=sum(u.get('delayed',False) for u in ds)))
        books.append(pd.DataFrame(dict(date=x.c.days,nav=x.nav,cash=x.a['cash'],**tag)))
        orders.append(x.f.assign(**tag))
        stops.extend([dict(**tag,**s) for s in ds])
    return info,controls,books,orders,stops
def prefix(key):
    m,cut=key;out=[]
    for r in rules('D2'):
        x=run('D2',m,r,'base');y=run('D2',m,r,'base',cut);n=len(y.nav)
        err=np.max(abs(x.nav[:n]-y.nav));ed=np.max(abs(x.d[:n]-y.d));et=np.max(abs(x.t[:n]-y.t))
        assert err<1e-7 and ed<1e-10 and et<1e-10,(m,r,err,ed,et)
        for k in ['a','left','right','quant','nl','nr','active']:
            np.testing.assert_allclose(getattr(x.h,k)[:n],getattr(y.h,k),equal_nan=True,atol=1e-10,rtol=0.)
        f=x.f[x.f.date<pd.Timestamp(cut)]
        pd.testing.assert_frame_equal(f,y.f,atol=1.e-7,rtol=0.,check_exact=False)
        out.append(dict(market=m,rule=r,cut=cut,nav_error=err,dist_error=ed,target_error=et,orders=len(f)))
    return out
if __name__=='__main__':
    jobs=list(product(GRID,MARKETS,CASES))
    with ProcessPoolExecutor(max_workers=6) as pool:
        out=[]
        for i,z in enumerate(pool.map(job,jobs)):
            out.append(z)
            if (i+1)%6==0:print('Gruppi',i+1,flush=True)
    for k,name in enumerate(['conti.csv','repliche.csv','serie.csv.gz','ordini.csv.gz','stop.csv.gz']):
        vals=sum([v[k] for v in out],[])
        df=pd.concat(vals,ignore_index=True) if k in [2,3] else pd.DataFrame(vals)
        save(df,name)
        print(name,len(df),flush=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        p=list(pool.map(prefix,product(MARKETS,['2024-06-14','2025-06-30'])))
    save(pd.DataFrame(sum(p,[])),'prefissi.csv')
    print('Prefissi OK',flush=True)
