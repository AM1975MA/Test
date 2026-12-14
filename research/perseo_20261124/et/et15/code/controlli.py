from diagnosi import *
def controls(m):
    h=signal('D2',m)
    with np.load(D/'D2'/(m+'.npz')) as file:
        cl=pd.DataFrame(file['close'],columns=h.u.c.q['tickers'][:-2],index=pd.DatetimeIndex(file['calendar']))
    n=np.log(cl.where(cl>0)).diff().rolling(63,min_periods=50).count().shift().loc[h.u.c.days].to_numpy()
    n=np.where(n>=50,n,63.)
    adj=np.sqrt((n-2)/(n-1))
    v=variances('D2',m)['Moto'];s=h.u.c.sig
    sets={'Corretto':np.where(v.ok,v.sig/adj,s),'Riduzione':s*adj}
    for foo in sets.values():assert np.isfinite(foo[h.active]).all()
    results=[];books=[];orders=[]
    for sc in CASES:
        ref=run('D2',m,'E14',sc)
        for key in ['Moto']+list(sets):
            target=v.dist if key=='Moto' else np.where(h.active,bounds(sets[key]),.055)
            y=run('D2',m,'E14',sc,customdist=target)
            d={col:metrics(y)[col]-metrics(ref)[col] for col in ['cagr','mdd','worst1','es5','orders','stops']}
            def identity(t):
                return set(zip(t.date,t.kind,t.ticker,np.sign(t.notional)))
            def filt(x):
                return x.f[(x.f.kind=='STOP')&(x.f.date>=BEGIN)]
            a=filt(ref);b=filt(y)
            dif=a.merge(b,on=['date','ticker'])
            both=dif[abs(dif.price_x-dif.price_y)>1.e-9]
            tag=dict(market=m,rule=key,scenario=sc)
            results.append(dict(**tag,**d,stop_set=len(identity(a)^identity(b)),changed_price=len(both),
                traded_set=len(identity(ref.f)^identity(y.f)),error=y.err))
            orders.append(y.f.assign(**tag));books.append(pd.DataFrame(dict(date=y.c.days,nav=y.nav,cash=y.a['cash'],**tag)))
    # Check times and slopes with independent least-squares calculations at every 23rd held observation.
    ref=run('D2',m,'E14','base')
    qt=hold(ref);i,j=np.where((qt>1e-7)&h.active&(ref.c.days>=BEGIN)[:,None])
    err=0.;values=[]
    for k,jj in zip(i[::23],j[::23]):
        end=cl.index.get_loc(ref.c.days[k])
        z=np.log(cl.iloc[end-64:end,jj].to_numpy())
        r=np.diff(z);ix=np.isfinite(r)
        if ix.sum()<50:continue
        X=np.array([np.ones(63),np.arange(63)]).T[ix]
        y=r[ix];b=np.linalg.lstsq(X,y,rcond=None)[0];res=y-X@b
        sr=np.linalg.norm(res)/np.sqrt(len(y)-1)
        if sr<=1e-10:continue
        err=max(err,abs(v.sig[k,jj]-sr))
        values.append([m,ref.c.days[k],cl.columns[jj],len(y),v.sig[k,jj],sr])
    assert err<1.e-10,(m,err)
    return results,books,orders,values
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        out=list(pool.map(controls,MARKETS))
    save(pd.DataFrame(sum([s[0] for s in out],[])),'controlli_moto.csv')
    for k,name in enumerate(['serie_moto','ordini_moto'],1):
        save(pd.concat(sum([s[k] for s in out],[]),ignore_index=True),name+'.csv.gz')
    save(pd.DataFrame(sum([s[3] for s in out],[]),columns=['market','date','ticker','n','fast','direct']),'regressioni.csv')
