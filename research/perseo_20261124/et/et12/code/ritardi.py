from estensione import *
def task(key):
    m,p=key
    u=copy.copy(prepare('D2',m))
    idx=np.arange(u.n)
    changed=np.r_[True,(np.diff(np.sort(u.ids,axis=1),axis=0)!=0).any(1)]
    u.review=np.where(idx<u.c.start,u.review,changed|(idx%5==p))
    s=trail(u);c=trail(u,True);base=target(u,s.visible);d=u.c.days
    out=[]
    assert np.max(abs(paths('D2',m,p)[0]-base))<1e-10
    for ref in ('UNICA','F8'):
        x=scenario('D2',m,ref,'base',custom=base)
        for k,e,j in spans(s.visible):
            if k<u.c.start or s.broken[k,j] or not np.isfinite(u.width[k,j]):continue
            i=np.flatnonzero(s.hit[:k+1,j])[-1];name=x.q['tickers'][j]
            mask=s.visible.copy();mask[k:e,j]=c.visible[k:e,j]
            tape=target(u,mask)
            y=scenario('D2',m,ref,'base',custom=tape)
            assert max(abs(x.nav[:k+1]-y.nav[:k+1]))<1e-7
            plan=np.flatnonzero(u.c.q['events'] & (idx>k))[0]
            def values(o):
                r=o.nav[k:]/x.nav[k]-1.
                return np.array([r[:6].min(),r[5],r[plan-k]])
            h,v,r=values(y)-values(x)
            orders=y.f[(y.f.ticker==name)&(y.f.date>=d[k])&(y.f.date<d[e])&(y.f.notional>0)]
            out.append(dict(market=m,reference=ref,phase=p,signal=d[i],ticker=name,review=d[k],end=d[e],next_plan=d[plan],
                    held=x.a['quantity'][k-1,j]>1.e-7,cancel=c.cancel[k,j],buy=orders.date.iloc[0] if len(orders) else None,
                    change_low_5=h,change_nav_5=v,change_nav_plan=r,error=y.err))
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=5) as pool:
        out=list(pool.map(task,product(MARKETS,range(5))))
    df=pd.DataFrame(sum(out,[])); save(df,'ritardi.csv')
    print(df.groupby(['reference','held']).size())
