from diversi import *
from robust import ready
@lru_cache(maxsize=3)
def one(m):
    u,b,t,d,v,r=ready(m)
    ctx=copy.copy(u);mask=ctx.c.q['events'];first=np.flatnonzero(mask&(u.c.days>=et.BEGIN))[0]
    ids=np.full_like(u.ids,u.cash);ids[:]=u.ids
    idx=np.arange(len(ids))
    fav=np.where(u.wa>=.5,u.ids[:,0],u.ids[:,1])
    ids[first:,0]=fav[first:];ids[first:,1]=u.cash
    ctx.ids=ids
    ctx.review=np.r_[True,(np.diff(np.sort(ids,axis=1),axis=0)!=0).any(1)]|(np.arange(u.n)%5==0)
    cl=pd.DataFrame(u.close)
    res={}
    for h in range(8,13):
        for lag in range(4,7):
            ctx.recover=(cl>cl.shift(lag)).shift(1,fill_value=False).values&(u.prev>cl.shift(2).rolling(h).max().values)
            z=et.trail(ctx,True);act=~(z.visible&z.state)
            w=np.zeros_like(b);w[idx,fav]=u.factor*act[idx,fav];w[:,u.cash]=1.-w[:,:u.cash].sum(1)
            w[:first]=t[:first];res[h,lag]=w
    base=simulate(u.c,res[10,5],d)
    fixed=pd.read_csv(O/'frontiera.csv').query("not flat and market==@m and k==1").iloc[0]
    assert abs(stats(base)['cagr']-fixed.cagr)<1.e-9
    return u,d,v,res
def single(p):
    u,d,v,res=one(p.market)
    dd=d.copy();sig=v[p.window]
    dd[u.c.start:,:-2]=np.where((~u.c.ma&np.isfinite(sig)&~(u.score>=p.cutoff))[u.c.start:],np.clip(sig[u.c.start:]*p.mult,p.low,p.high),p.low)
    x=simulate(u.c,res[p.breakout,p.recovery],dd)
    s=stats(x)
    return dict(market=p.market,draw=p.draw,dcagr=s['cagr']-p.cagr,dmdd=s['mdd']-p.mdd,des5=s['es5']-p.es5,**s)
def fixedstress(key):
    m,n=key
    c=setup(m);t,_=tape(c,np.full(58,n))
    return [dict(market=m,k=n,scenario=sc,**stats(simulate(c,t,c.dist,sc))) for sc in SC[1:]]
if __name__=='__main__':
    a=pd.read_csv(O/'perturbazioni.csv').to_dict('records')
    with ProcessPoolExecutor(6) as pool:
        write(list(pool.map(single,[NS(**v) for v in a],chunksize=12)),'solo_perturbazioni')
        for m in M:setup(m)
        write(sum(pool.map(fixedstress,product(M,range(1,11)),chunksize=2),[]),'costi_fissi')
