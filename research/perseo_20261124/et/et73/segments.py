"""Reprice B75 versus the same E14 prefix. No fill at the split for the sake of splitting."""
from base import *
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
C=engine()
D={}
def prep(m):
    c=C.load(m)
    mask,a=old.periods(m,c)
    z=get('labels',67).query('market==@m').sort_values('mi')
    b=get('labels',70).query('market==@m').sort_values('mi')
    for f in K+['event','end','days','full_days','reset']:
        assert np.array_equal(z[f],b[f])
    s=get('signals',64).query('market==@m').sort_values('mi')
    assert (s.known<s.date).all() and (s.cutoff<s.date).all() and s.complete.all()
    assert np.array_equal(c.names[c.ids[c.bound[:-1]]],s[['fav','other']])
    assert np.array_equal(c.bound[1:]-c.bound[:-1],z.full_days)
    assert np.array_equal(a.stop.values-a.start.values,z.days)
    return c,list(a.itertuples()),list(z.itertuples()),C.target(c,np.full(82,.75))
def case(job):
    m,i=job
    c,a,z,alt=D[m]
    row=z[i]
    s,t,b=a[i].start,a[i].stop,a[i].end_index
    v=min(s+5,t)
    assert str(c.days[t].date())==row.event and str(c.days[b].date())==row.end
    assert row.mi==i and row.date==str(c.days[s].date())
    w=c.original[:b+1].copy()
    w[s:t]=alt[s:t]
    h=C.trim(c,b)
    x=C.simulate(h,w,h.dist)
    u=c.unit
    pre=np.max(abs(x.nav[:s+1]-u.nav[:s+1]))
    assert pre<2e-6 and x.err<2e-6
    pre1=x.i<s
    pre2=u.i<s
    for f in ['i','j','v','fee','px']:
        np.testing.assert_allclose(getattr(x,f)[pre1],getattr(u,f)[pre2],atol=1.e-7,rtol=0.)
    assert [r['kind'] for r in x.tr[:pre1.sum()]]==[r['kind'] for r in u.tr[:pre2.sum()]]
    # Fresh prefix run stopping at C.
    h2=C.trim(c,v)
    short=C.simulate(h2,w[:v+1],h2.dist)
    delta=abs(x.nav[:v+1]-short.nav).max()
    assert delta<2.e-6 and np.array_equal(short.i,x.i[x.i<v])
    gaps=100*(x.nav[[v,t,b]]-u.nav[[v,t,b]])/u.nav[s]
    first,total,after=gaps
    err=abs(total-row.NETTO)
    assert err<1.e-9 and abs(after-row.PIANO)<1.e-9
    rec=dict(market=m,mi=i,month=row.month,date=row.date,cut=c.days[v],event=row.event,end=row.end,
        days=t-s,full_days=b-s,reset=row.reset,common=row.common,first=first,rest=total-first,
        total=total,after=after,parity=err,prefix_error=pre,cut_error=delta,ledger_error=x.err,
        start_nav=u.nav[s],cut_b=x.nav[v],cut_e=u.nav[v],stop_b=x.nav[t],stop_e=u.nav[t])
    traces=[]
    daily=[]
    for arm,q in [('B75',x),('E14',u)]:
        for j in np.flatnonzero((q.i>=s)&(q.i<b)):
            k=q.i[j]
            traces.append(dict(market=m,mi=i,arm=arm,date=c.days[k],part=('first' if k<v else 'rest' if k<t else 'after'),
              ticker=c.names[q.j[j]],kind=q.tr[j]['kind'],notional=q.v[j],fee=q.fee[j]))
        for j in range(s,b+1):
            daily.append(dict(market=m,mi=i,arm=arm,date=c.days[j],nav=q.nav[j]))
    return rec,traces,daily
if __name__=='__main__':
    for m in M:D[m]=prep(m)
    with ProcessPoolExecutor(5,mp_context=mp.get_context('fork')) as pool:
        out=list(pool.map(case,[(m,i) for i in range(82) for m in M],chunksize=2))
    rec,traces,daily=zip(*out)
    z=pd.DataFrame(rec)
    assert len(z)==246 and (z.loc[z.days<=5,'rest']==0).all()
    np.testing.assert_allclose(z['first']+z.rest,z.total,rtol=0,atol=1e-12)
    save(z,'segments')
    for name,q in [('paired_orders',traces),('paired_nav',daily)]:
        pack(pd.DataFrame([x for entries in q for x in entries]),name)
    print(z[['cut_error','parity','ledger_error']].max())
