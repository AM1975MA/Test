from simula import *
from robust import ready
def cash_test(key):
    m,r=key;c=load_m(m)
    if r=='confine':
        p=np.tile([0.,.999,.001,0.],(58,1));name='99.9_0.1'
    else:p=static(r);name=r
    full=target(c,p);cash=target(c,p,cash=True)
    solo=target(c,static('Solo'));alone=solo.copy()
    low=np.repeat(desires(c,p)[:,0],c.lens)
    for t in [alone]:
        w=t[c.first:,:-2]*low[:,None];t[c.first:,:-2]=w
        t[c.first:,c.cash]=1.-w.sum(1)
        t[-1]=c.original[-1]
    unclipped=full.copy()
    ix=np.arange(c.first,c.n-1)
    fav=c.legdays[:-1,0]
    present=unclipped[ix,fav]>0
    unclipped[ix,fav]=low[:-1]*c.factor[ix]*present
    unclipped[ix,c.cash]=1.-unclipped[ix,:-2].sum(1)
    altered=(abs(full[:,:-2]-unclipped[:,:-2]).max(1)>1.e-10).sum()
    out=[]
    for arm,t in [('pieno',full),('cash',cash),('solo_ridotto',alone),('senza50',unclipped)]:
        for sc in (SC if r in ['90_10','E14'] else ['base']):
            x=simulate(c,t,c.dist,sc)
            out.append(dict(market=m,rule=name,mode=arm,scenario=sc,cap_days=altered,**stats(x)))
    return out
@lru_cache(maxsize=3)
def change(m):
    u,b,t,d,v,r=ready(m)
    w=np.where(u.wa>.5,.90,.10)
    cl=pd.DataFrame(u.close)
    res={};first=load_m(m).first
    for h in range(8,13):
        for lag in range(4,7):
            ctx=copy.copy(u);ctx.recover=(cl>cl.shift(lag)).shift(1,fill_value=False).values&(u.prev>cl.shift(2).rolling(h).max().values)
            z=et.trail(ctx,True)
            ii=np.arange(u.n)[:,None]
            ok=~(z.visible&z.state)[ii,u.ids] & (u.ids<u.cash)
            ww=np.column_stack([w,1.-w])
            ww=np.where(ok.all(axis=1)[:,None],ww,np.minimum(.5,ww))*ok*u.factor[:,None]
            tar=np.zeros_like(t)
            tar[ii,u.ids]=ww
            tar[:,u.cash]=1.-tar.sum(1)
            assert tar.min()>-1.e-10 and tar[:,:-2].max()<=.90000001
            tar[:first]=t[:first]
            res[h,lag]=tar
    x=simulate(u.c,res[10,5],d)
    ref=get('conti').query("market==@m and rule=='90_10' and start==2022").iloc[0]
    assert abs(stats(x)['cagr']-ref.cagr)<1.e-8
    return u,d,v,res
def one_draw(args):
    m,i,a=args
    u,d,v,res=change(m)
    lo,hi,mul=.05+.01*a[0],.11+.02*a[1],2.7+.6*a[2]
    w=53+int(21*a[3]);score=.08+.04*a[4];h=8+int(5*a[5]);lag=4+int(3*a[6])
    dd=d.copy();sig=v[w]
    dd[u.c.start:,:-2]=np.where((~u.c.ma&np.isfinite(sig)&~(u.score>=score))[u.c.start:],np.clip(sig[u.c.start:]*mul,lo,hi),lo)
    x=simulate(u.c,res[h,lag],dd)
    return dict(market=m,draw=i,**stats(x))
def omit(job):
    m,i,r=job;c=load_m(m)
    a=policy(m,2024,'Margine')
    reset=policy(m,2024,r)
    base=a.copy();a[i]=reset[i]
    pos=c.bound[i]
    t=target(c,a)
    xt=target(c,base)
    assert np.max(abs(t[:pos]-xt[:pos]))<1.e-10
    impacted=np.max(abs(t-xt))>1.e-10
    old=get('conti').query("market==@m and start==2024 and scenario=='base'").set_index('rule')
    result=stats(simulate(c,t,c.dist),2024) if impacted else old.loc['Margine']
    return dict(market=m,month=MOS[i],reference=r,changed=impacted,cagr=result['cagr'],mdd=result['mdd'],
                contribution=old.loc['Margine','cagr']-result['cagr'],remaining=result['cagr']-old.loc[r,'cagr'])
def early():
    a=get('mensili').query("start==2024 and scenario=='base' and month<'2026-08'")
    out=[]
    for (m,r),v in a.groupby(['market','rule']):
        d=load_m(m).days
        years=(d[d.searchsorted('2026-08-01')]-d[d.searchsorted('2024-01-01')]).days/365.2425
        out.append(dict(market=m,rule=r,months=len(v),cagr=np.expm1(v.logret.sum()/years)))
    save(out,'taglio')
def main():
    from scipy.stats import qmc
    early()
    samples=qmc.LatinHypercube(7,seed=20261215).random(128)
    for m in M:change(m)
    with ProcessPoolExecutor(7) as pool:
        a=list(pool.map(cash_test,product(M,['90_10','80_20','E14','confine'])))
        save(sum(a,[]),'cassa')
        print('cassa',flush=True)
        a=list(pool.map(omit,product(M,range(24,58),['E14','Solo','90_10']),chunksize=2))
        save(a,'ripristini')
        print('ripristini',flush=True)
        a=pd.DataFrame(pool.map(one_draw,[(m,i,s) for m in M for i,s in enumerate(samples)],chunksize=5))
    for file,name in [('perturbazioni','E14'),('solo_perturbazioni','Solo')]:
        u=pd.read_csv(P/'et28'/'out'/(file+'.csv')).set_index(['market','draw'])
        for field in ['cagr','mdd','es5']:
            a[field+'_'+name]=a.set_index(['market','draw']).index.map(u[field])
    assert np.isfinite(a.drop(columns='market')).all().all()
    save(a,'sensibilita90')
if __name__=='__main__':main()
