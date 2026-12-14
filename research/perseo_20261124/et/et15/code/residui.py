from conti15 import *
VOL=['Moto','Innovazione','Mercato']
RULER=VOL+[a+'Coda' for a in VOL]
@lru_cache(maxsize=2)
def variances(v,m,cut=None):
    h=signal(v,m,cut);u=h.u;c=u.c;d=c.days
    with np.load(D/v/(m+'.npz')) as file:
        cl=pd.DataFrame(file['close'],columns=c.q['tickers'][:-2],index=pd.DatetimeIndex(file['calendar'])).loc[:d[-1]]
    lc=np.log(cl.where(cl>0));r=lc.diff()
    def past(x):return x.shift().loc[d].to_numpy()
    def roll(x):return x.rolling(63,min_periods=50)
    def residual(f):
        y=r.where(f.notna());f=f.where(y.notna())
        vary=roll(y).var();varf=roll(f).var()
        return np.sqrt((vary-roll(y).cov(f)**2/varf.where(varf>0)).clip(lower=0))
    clock=pd.DataFrame(np.broadcast_to(np.arange(len(r))[:,None],r.shape),index=r.index,columns=r.columns)
    bm=pd.DataFrame(np.broadcast_to(r[c.bm].to_numpy()[:,None],r.shape),index=r.index,columns=r.columns)
    mot=residual(clock);market=residual(bm);market[c.bm]=np.nan
    w=np.arange(-10.,11.);w/=w@w
    slope21=sum(k*lc.shift(i+1) for i,k in enumerate(w[::-1]))
    pred=roll(r-slope21).std()
    np.testing.assert_allclose(past(roll(r).std()),c.sig,equal_nan=True,rtol=0.,atol=1.e-12)
    out={}
    for key,s in zip(VOL,[mot,pred,market]):
        dev=past(s)
        ok=np.isfinite(dev)&(dev>1.e-10)&np.isfinite(c.sig)
        sig=np.where(ok,dev,c.sig)
        if key=='Moto':assert np.nanmax(sig-c.sig)<1.e-9
        with np.errstate(divide='ignore',invalid='ignore'):
            hist=pd.DataFrame(h.adv/sig).shift().rolling(504,min_periods=126)
        q99=hist.quantile(.99,interpolation='linear').to_numpy()
        n=hist.count().to_numpy();factor=np.clip((252+n*q99/3)/(252+n),.04/.055,.15/.12)
        a=np.where(np.isfinite(factor),factor,1.)
        for k,b in [(key,np.ones_like(a)),(key+'Coda',a)]:
            z=np.where(h.active,bounds(sig)*b,.055)
            assert np.isfinite(z).all() and z.min()>=.04-1e-10 and z.max()<=.15+1.e-10
            out[k]=SimpleNamespace(sig=sig,ratio=b,dist=z,ok=ok)
    return out
def variant(v,m,r,sc,cut=None):
    V=variances(v,m,cut)[r]
    x=run(v,m,'E14',sc,cut,customdist=V.dist)
    x.r=r
    return x
def sim(job):
    v,m,sc=job;info=[];books=[];orders=[];stop=[]
    for r in RULER:
        x=variant(v,m,r,sc)
        tag=dict(version=v,market=m,rule=r,scenario=sc)
        ds=exits(x)
        info.append(dict(**tag,**metrics(x),same_open=sum(u['same_open'] for u in ds),delayed=0))
        books.append(pd.DataFrame(dict(date=x.c.days,nav=x.nav,cash=x.a['cash'],**tag)))
        orders.append(x.f.assign(**tag))
        stop.extend([dict(**tag,**s) for s in ds])
    return info,books,orders,stop
def truncated(key):
    m,cut=key;out=[]
    for r in RULER:
        x=variant('D2',m,r,'base'); y=variant('D2',m,r,'base',cut);n=len(y.nav)
        a=variances('D2',m)[r];b=variances('D2',m,cut)[r]
        np.testing.assert_allclose(a.sig[:n],b.sig,atol=1e-10,rtol=0,equal_nan=True)
        for k in ('dist','ratio'): np.testing.assert_allclose(getattr(a,k)[:n],getattr(b,k),atol=1e-10,rtol=0)
        err=np.max(abs(x.nav[:n]-y.nav));ed=np.max(abs(x.d[:n]-y.d))
        assert err<1e-7 and ed<1e-10
        pd.testing.assert_frame_equal(x.f[x.f.date<pd.Timestamp(cut)],y.f,atol=1e-7,rtol=0.,check_exact=False)
        out.append(dict(market=m,rule=r,cut=cut,nav_error=err,dist_error=ed,orders=len(y.f)))
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=6) as pool:
        out=list(pool.map(sim,product(GRID,MARKETS,CASES),chunksize=2))
    for k,name in enumerate(['conti_R.csv','serie_R.csv.gz','ordini_R.csv.gz','stop_R.csv.gz']):
        vals=sum([v[k] for v in out],[])
        df=pd.concat(vals,ignore_index=True) if k in [1,2] else pd.DataFrame(vals)
        save(df,name);print(name,len(df),flush=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        save(pd.DataFrame(sum(pool.map(truncated,product(MARKETS,['2024-06-14','2025-06-30'])),[])),'prefissi_R.csv')
    print('Prefissi R OK')
