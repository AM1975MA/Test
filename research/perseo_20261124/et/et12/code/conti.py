from motore12 import *
@lru_cache(maxsize=2)
def control(key):
    d=read(D/(key+'_ET11.csv.gz'))
    return {(v,m,r,sc):x.reset_index(drop=True) for (v,m,r,sc),x in d.groupby(['version','market','rule','scenario'])}
def validate(key,x):
    if x.r not in ('F7','UNICA','ET07','F8','NoTrail'):return
    f=control('ordini')[key]
    nav=control('serie')[key]
    assert pd.DatetimeIndex(nav.date).equals(x.c.days)
    pd.testing.assert_frame_equal(x.f[['date','ticker','kind']],f[['date','ticker','kind']])
    err=max(np.max(abs(f[k]-x.f[k])) for k in ['notional','price','fee'])
    en=max(abs(nav.nav.to_numpy()-x.nav));ec=max(abs(nav.cash_after.to_numpy()-x.a['cash']))
    assert max(en,err,ec)<1.e-7,(key,en,err,ec)
    return dict(order_error=err,nav_error=en,cash_error=ec,checked=len(f))
def job(key):
    v,m,r,sc=key
    x=scenario(*key);u=prepare(v,m)
    tag=dict(version=v,market=m,rule=r,scenario=sc)
    ref=validate(key,x);info=metrics(x);info['target_error']=u.err
    t=x.t;ix=np.arange(len(t));a,b=x.q['d1'][0],x.q['d2'][0]
    name=x.q['tickers'];l=x.book['ledger']
    daily=pd.DataFrame(dict(date=x.c.days,nav=x.nav,cash=x.a['cash'],a=name[a],b=name[b],A=t[ix,a],B=t[ix,b],exposure=l[:,12],blocked=l[:,11],stops=l[:,8],risk_cap=x.q['g']))
    return dict(**tag,**info),daily.assign(**tag),x.f.assign(**tag),dict(**tag,**ref) if ref else None
def check_prefix(m):
    rows=[]
    for r in ALL:
        key=('D2',m,r,'base')
        x=scenario(*key)
        for day in ['2024-06-14','2025-06-30']:
            z=scenario(*key,cut=day)
            n=len(z.nav);te=np.max(abs(x.t[:n]-z.t));err=np.max(abs(x.nav[:n]-z.nav))
            pd.testing.assert_frame_equal(x.f[x.f.date<pd.Timestamp(day)].reset_index(drop=True),z.f,rtol=0,atol=1.e-7)
            assert te<1.e-10 and err<1.e-7
            rows.append(dict(market=m,rule=r,cut=day,target_error=te,nav_error=err,orders=len(z.f)))
    return rows
def main():
    alltab=[];books=[];orders=[];refs=[];tasks=list(tasklist())
    with ProcessPoolExecutor(max_workers=6) as pool:
        for i,(t,b,f,ref) in enumerate(pool.map(job,tasks,chunksize=12)):
            alltab.append(t);books.append(b);orders.append(f)
            if ref:refs.append(ref)
            if (i+1)%100==0:print('conti',i+1,flush=True)
        save(pd.DataFrame(alltab),'conti.csv');save(pd.DataFrame(refs),'repliche.csv')
        print('conti',len(alltab),'controlli',len(refs),flush=True)
        checks=[pool.submit(check_prefix,m) for m in MARKETS]
        save(pd.concat(orders),'ordini.csv.gz');save(pd.concat(books),'serie.csv.gz')
        cr=sum([f.result() for f in checks],[])
        save(pd.DataFrame(cr),'prefissi.csv')
    print('tagli',len(cr),flush=True)
if __name__=='__main__':main()
