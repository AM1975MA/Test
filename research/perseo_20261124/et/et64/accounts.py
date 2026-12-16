"""ET66. Pairs remain frozen for prediction only. Reset to E14 at the first changed role."""
from shared import *
from concurrent.futures import ProcessPoolExecutor
from itertools import product
from functools import lru_cache
import multiprocessing as mp
C=engine()
RULES=['E14','UNICA','CONTINUO','PARI','FAVORITO','MOM63','BASE','REG','DIRETTO','MARGINE','STABILE','STAB_E14']
@lru_cache(maxsize=3)
def frozen(m):
    d=get('directions').query("market==@m").sort_values('mi')
    u=get('application').query("market==@m").sort_values('mi')
    c=C.load(m)
    assert list(d.month)==list(C.MONTH[24:]) and list(d.date)==list(c.days[c.bound[24:-1]].strftime('%Y-%m-%d'))
    assert np.array_equal(u.start,c.bound[:-1]) and np.array_equal(u.end_index,c.bound[1:])
    for r in d.itertuples():
        assert list(c.names[c.ids[c.bound[r.mi]]])==[r.fav,r.other]
    return d,u
def target(m,r):
    c=C.load(m)
    if r=='UNICA':return c.unica.copy(),np.full_like(c.dist,.055)
    if r=='E14':return c.original.copy(),c.dist
    d,u=frozen(m)
    w=np.full(82,np.nan)
    if r in ['CONTINUO','PARI']:w[24:]=.5
    elif r=='STAB_E14':w[24:]=np.where(d.STABILE==0,np.nan,.5-.25*d.STABILE)
    else:w[24:]=.5-.25*d[r]
    t=C.target(c,w)
    if r!='CONTINUO':
        for z in u.itertuples():
            st=z.start;stop=z.stop;en=z.end_index
            assert np.all(c.ids[st:stop]==c.ids[st])
            if stop<en:
                assert np.any(c.ids[stop]!=c.ids[st])
                t[stop:en]=c.original[stop:en]
            if z.mi>=24 and np.isfinite(w[z.mi]):
                good=np.where((~c.susp[st:stop].any(1))&(c.v[st:stop]!=.5))[0]+st
                actual=t[good,c.ids[good,1]]
                np.testing.assert_allclose(actual,w[z.mi]*c.u.factor[good],rtol=0.,atol=1e-10)
    assert abs(t[:c.bound[24]]-c.original[:c.bound[24]]).max()<1e-10
    return t,c.dist
def run(job):
    m,r=job;c=C.load(m);t,d=target(m,r)
    stats=[];annual=[];months=[];orders=[]
    nav=pd.DataFrame({'date':c.days})
    for sc in C.SC:
        x=C.simulate(c,t,d,sc)
        assert x.err<2e-6
        if r in ['UNICA','E14','CONTINUO']:
            ref=get('parity').query('market==@m and rule==@r and scenario==@sc').iloc[0]
            assert abs(x.nav[-1]-ref.terminal)<2e-6
        if r!='UNICA' and sc=='base':
            k=c.bound[24]+1
            assert abs(x.nav[:k]-c.unit.nav[:k]).max()<2e-6
        nav[sc]=x.nav
        fills=C.fills(x).drop(columns='price')
        orders.append(fills.assign(scenario=sc))
        tag=dict(market=m,rule=r,scenario=sc)
        for year in (2020,2022,2024):
            k=x.days.searchsorted(str(year)+'-01-01')
            stats.append(dict(**tag,year=year,start=x.days[k],end=x.days[-1],start_nav=x.nav[k],end_nav=x.nav[-1],
                 elapsed=(x.days[-1]-x.days[k]).days/365.2425,fees=x.fee[x.i>=k].sum(),**C.stats(x,year)))
        for year in range(2020,2027):
            a=c.cal[(year-2020)*12];b=c.cal[min(82,(year-2019)*12)]
            v=x.nav[a:b+1]
            annual.append(dict(**tag,year=year,ret=v[-1]/v[0]-1,mdd=(v/np.maximum.accumulate(v)-1).min()))
        change=np.diff(np.log(x.nav[c.cal]))
        np.testing.assert_allclose(change[24:],C.monthly(x),atol=1e-12,rtol=0.)
        for month,logret in zip(C.MONTH,change):
            months.append(dict(**tag,month=month,logret=logret,ret=np.expm1(logret)))
    return stats,annual,months,nav.assign(rule=r),pd.concat(orders).assign(rule=r)
if __name__=='__main__':
    assert len(get('parity'))==36
    for m in M:C.load(m)
    with ProcessPoolExecutor(5,mp_context=mp.get_context('fork')) as pool:
        out=list(pool.map(run,product(M,RULES)))
    for group,k in zip(list(zip(*out))[:3],['accounts','annual','monthly']):save(sum(group,[]),k)
    for i,m in enumerate(M):
        a=out[i*len(RULES):(i+1)*len(RULES)]
        for idx,name in [(3,'nav'),(4,'orders')]:
            z=pd.concat([entry[idx] for entry in a],ignore_index=True)
            pack(z,name+'_'+m)
            print(m,name,len(z))
    print('accounts',len(out)*len(C.SC),'max ledger error',get('accounts').error.max())
