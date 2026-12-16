"""ET75. Rebuild all accounts from archived E14, keep simulated fills without raw quotes."""
from base import *
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from functools import lru_cache
import multiprocessing as mp
C=engine()
CTRL=['UNICA','E14','NETTO']
POL=CTRL+['DUE','PARI']
@lru_cache(maxsize=3)
def frozen(m):
    c=C.load(m)
    mask,a=old.periods(m,c)
    d=get('forecast').query('market==@m').sort_values('mi')
    assert list(d.month)==list(C.MONTH[24:]) and list(d.date)==list(c.days[c.bound[24:-1]].strftime('%Y-%m-%d'))
    assert np.array_equal(d[['A','B']],c.names[c.ids[c.bound[24:-1]]])
    return c,mask,d,old.packed('nav_'+m,P/'et70/tables'),old.packed('orders_'+m,P/'et70/tables')
def simulate(job):
    m,r=job;c,mask,d,nav0,orders0=frozen(m)
    if r=='E14':t,dist=c.original,c.dist
    elif r=='UNICA':t,dist=c.unica,np.full_like(c.dist,.055)
    else:
        active=np.r_[np.zeros(24,dtype=bool),np.ones(58,bool) if r=='PARI' else d[r].values]
        t=c.original.copy();dist=c.dist
        b75=C.target(c,np.full(82,.5 if r=='PARI' else .75))
        apply=active[c.mi]&mask
        t[apply]=b75[apply]
        assert np.array_equal(t[~mask],c.original[~mask]) and np.array_equal(t[:c.bound[24]],c.original[:c.bound[24]])
    stats=[];annual=[];months=[];orders=[];check=[]
    nav=pd.DataFrame({'date':c.days})
    for sc in C.SC:
        x=C.simulate(c,t,dist,sc)
        assert x.err<2e-6
        f=C.fills(x).drop(columns='price')
        tag=dict(market=m,rule=r,scenario=sc)
        if r in CTRL:
            b=r
            v=nav0[nav0.rule==b]
            assert list(v.date)==list(c.days.strftime('%Y-%m-%d'))
            delta=max(abs(x.nav-v[sc].values))
            assert delta<2.e-6
            o=orders0[(orders0.rule==b)&(orders0.scenario==sc)][f.columns].reset_index(drop=True)
            o.date=pd.to_datetime(o.date)
            pd.testing.assert_frame_equal(o,f,rtol=0.,atol=1.e-7)
            check.append(dict(**tag,orders=len(f),max_nav_error=delta,max_order_error=max(abs(o.notional-f.notional))))
        if r!='UNICA' and sc=='base':
            k=c.bound[24]+1
            assert np.max(abs(x.nav[:k]-c.unit.nav[:k]))<2e-6
        nav[sc]=x.nav
        orders.append(f.assign(scenario=sc))
        for year in (2020,2022,2024):
            k=x.days.searchsorted(str(year)+'-01-01')
            stats.append(dict(**tag,year=year,start=x.days[k],end=x.days[-1],start_nav=x.nav[k],end_nav=x.nav[-1],
                 elapsed=(x.days[-1]-x.days[k]).days/365.2425,fees=x.fee[x.i>=k].sum(),**C.stats(x,year)))
        for year in range(2020,2027):
            a=c.cal[(year-2020)*12];b=c.cal[min(82,(year-2019)*12)]
            v=x.nav[a:b+1]
            annual.append(dict(**tag,year=year,ret=v[-1]/v[0]-1,mdd=(v/np.maximum.accumulate(v)-1).min()))
        change=np.diff(np.log(x.nav[c.cal]))
        plans=np.diff(np.log(x.nav[c.bound]))
        np.testing.assert_allclose(change[24:],C.monthly(x),atol=1e-12,rtol=0.)
        for month,logret,plan in zip(C.MONTH,change,plans):
            months.append(dict(**tag,month=month,logret=logret,plan=plan))
    return stats,annual,months,check,nav.assign(rule=r),pd.concat(orders).assign(rule=r)
if __name__=='__main__':
    for m in M:frozen(m)
    with ProcessPoolExecutor(5,mp_context=mp.get_context('fork')) as pool:
        out=list(pool.map(simulate,product(M,POL)))
    for group,k in zip(list(zip(*out))[:4],['accounts','annual','monthly','parity']):save(sum(group,[]),k)
    for i,m in enumerate(M):
        a=out[i*len(POL):(i+1)*len(POL)]
        for idx,name in [(4,'nav'),(5,'orders')]:
            z=pd.concat([entry[idx] for entry in a],ignore_index=True)
            pack(z,name+'_'+m)
            print(m,name,len(z))
    print('accounts',len(out)*len(C.SC),'max ledger error',get('accounts').error.max())
