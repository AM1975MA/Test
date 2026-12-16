"""Audit plans, reference ledgers and strictly lagged information before any fit."""
from shared import *
from concurrent.futures import ProcessPoolExecutor
C=engine()
def check_ref(m):
    c=C.load(m)
    old=pd.read_csv(P/'et55/out/accounts.csv').query("market==@m and group=='BASE' and year==2022")
    nav=pd.read_csv(P/f'et55/out/nav_{m}.csv',parse_dates=['date']).set_index('date')
    orders=pd.read_csv(P/f'et55/out/trades_{m}.csv',parse_dates=['date'])
    et35=pd.read_csv(P/'et35/out/accounts.csv').query("market==@m and start==2022 and year==2022 and rule=='50_50'")
    w=np.r_[np.full(24,np.nan),np.full(58,.5)]
    tests=[('E14',c.original,c.dist),('UNICA',c.unica,np.full_like(c.dist,.055)),('CONTINUO',C.target(c,w),c.dist)]
    rows=[]
    for rule,t,d in tests:
        for sc in C.SC:
            x=C.simulate(c,t,d,sc)
            a=C.stats(x)
            ref=et35.query('scenario==@sc') if rule=='CONTINUO' else old.query('model==@rule and scenario==@sc')
            assert len(ref)==1
            r=ref.iloc[0]
            col=['cagr','mdd','worst','es5','vol','orders','stops','turnover','cost_pa']
            err=max(abs(a[k]-r[k]) for k in col)
            assert err<1e-9 and x.err<2e-6,(m,sc,rule,err)
            ne=oe=np.nan
            if rule!='CONTINUO':
                ne=abs(x.nav[-1]-r.capital)
                if sc=='base':
                    assert x.days.equals(nav.index)
                    ne=max(ne,np.max(abs(x.nav-nav['BASE_'+rule].values)))
                    actual=C.fills(x).drop(columns='price')
                    expected=orders.query("group=='BASE' and model==@rule")[actual.columns].reset_index(drop=True)
                    pd.testing.assert_frame_equal(actual,expected,rtol=0.,atol=1e-7)
                    oe=len(actual)
                assert ne<2e-6,ne
            rows.append(dict(market=m,rule=rule,scenario=sc,stats_error=err,nav_error=ne,orders_checked=oe,
                             ledger_error=x.err,days=len(x.nav),terminal=x.nav[-1],ref_cagr=a['cagr'],ref_mdd=a['mdd']))
    return rows
def indicators(p):
    z=np.log(np.where(p[-64:]>0,p[-64:],np.nan))
    r=np.diff(z,axis=0)
    ok=np.isfinite(r).all(1)
    n21=int(ok[-21:].sum());n63=int(ok.sum())
    diag=dict(n21=n21,n63=n63)
    if n21<15 or n63<45:return diag
    f=r[ok];t=r[-21:][ok[-21:]]
    d=f[:,0]-f[:,1];s=t[:,0]-t[:,1]
    sd=f.std(0,ddof=1)
    if min(sd)<=0:return diag
    peak=pd.DataFrame(z[-63:]).ffill().values[-1]-np.nanmax(z[-63:],axis=0)
    cont=np.sign(s).mean()
    reg=int(s.std(ddof=1)>d.std(ddof=1))
    return dict(**diag,r21=s.sum(),r63=d.sum(),vol=d.std(ddof=1),rise=(t[:,0]>0).mean()-(t[:,1]>0).mean(),
                ratio=np.log(sd[0]/sd[1]),peak=peak[0]-peak[1],continuity=cont,regime=reg,interaction=cont*reg)
def data(m):
    c=C.load(m)
    ref=pd.read_csv(P/'et35/out/signals32.csv').query("market==@m").sort_values('month').reset_index(drop=True)
    ref63=pd.read_csv(P/'et63/out/coverage.csv').query("market==@m").set_index('month')
    plans=C.et.read(C.et.D/'piani.csv').query("market==@m").set_index('date')
    with np.load(C.P/f'et20/dati/{m}.npz') as raw:
        ix=pd.DatetimeIndex(raw['dates']);nm=pd.Index(raw['names']);mat=raw['close'];op=raw['open']
    signals,rev=C.inputs(m)
    rows=[];labels=[];events=[]
    for i,rec in enumerate(signals):
        v=ref.iloc[i];month=v.month
        assert all(rec[k]==v[k] for k in ['month','fav','other','market'])
        assert all(rec[k]==pd.Timestamp(v[k]) for k in ['date','cutoff','end'])
        assert abs(rec['base_w']-v.base_w)<1e-12
        plan=plans.loc[rec['date']]
        assert {plan.a,plan.b}=={v.fav,v.other}
        assert abs((plan.weight_a if plan.a==v.fav else 1-plan.weight_a)-(1-rec['base_w']))<1e-11
        j=ix.get_loc(rec['date']);end=ix.get_loc(rec['end'])
        jj=nm.get_indexer([v.fav,v.other])
        assert min(jj)>=0 and j<end and pd.Timestamp(plan.known)<rec['date'] and pd.Timestamp(plan.prior)<=ix[j-1]==rec['cutoff']<rec['date']
        p=mat[j-64:j,jj];f=indicators(p)
        assert f==indicators(mat[:j,jj]) and f['n63']==rec['joint63']
        inv=indicators(p[:,::-1])
        if 'continuity' in f:
            for k in ['r21','r63','rise','ratio','peak','continuity','interaction']:assert abs(f[k]+inv[k])<1e-12
        meta=dict(mi=i,market=m,month=month,date=v.date)
        rows.append(dict(**meta,cutoff=v.cutoff,known=plan.known,prior=plan.prior,fav=v.fav,other=v.other,
                         preference=1-rec['base_w'],complete='continuity' in f,**f))
        pair=op[np.ix_([j,end],jj)]
        ok=np.isfinite(pair).all() and (pair>0).all()
        a,b=pair[1]/pair[0]-1 if ok else [np.nan,np.nan]
        common=strict=False
        if i>=24:
            q=ref63.loc[v.month]
            assert all(q[k]==v[k] for k in ('date','end','cutoff','fav','other')) and ok
            if q.valid:np.testing.assert_allclose([a,b],[q.fav_ret,q.other_ret],atol=1.e-11,rtol=0.)
            common=q.all_valid;strict=q.all_strict
        labels.append(dict(**meta,end=v.end,available=ok,gap=100*(a-b),win=(np.sign(a-b)+1)/2,
                           mean_return=50*(a+b),common=common,strict=strict))
        st,en=c.bound[i:i+2]
        changed=np.flatnonzero((c.ids[st:en]!=c.ids[st]).any(1))
        stop=st+changed[0] if len(changed) else en
        events.append(dict(**meta,start=st,stop=stop,end_index=en,reset=stop<en,reset_date=c.days[stop] if stop<en else None))
    return rows,labels,events
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:
        checks=pd.DataFrame(sum(pool.map(check_ref,M),[]))
        save(checks,'parity')
        print('ET55 and ET35',len(checks),'maxima',checks[['nav_error','stats_error','ledger_error']].max())
        out=list(pool.map(data,M))
    features,labels,events=[pd.DataFrame(sum(group,[])).sort_values(['mi','market']).reset_index(drop=True) for group in zip(*out)]
    assert len(labels)==246 and labels.common.sum()==153 and labels.strict.sum()==90
    assert list(labels.loc[~labels.available,'month'])==['2020-05','2020-06']
    for z,k in [(features,'signals'),(labels,'labels'),(events,'application')]:save(z,k)
    print(features.groupby('market')[['complete','n21','n63']].agg(['min','sum']))
