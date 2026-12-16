"""One review based on five observed opening valuations. Keep late or non-eligible months on E14."""
from paths import C,A,frozen,tapes,mp,ProcessPoolExecutor,pack
from base04 import *
from functools import lru_cache
EARLY=['Live','Start','Distance','Half']
@lru_cache(maxsize=3)
def flags(m):
    f=get('early_forecasts')
    a=f[f.market==m].sort_values('month').reset_index(drop=True)
    c=C.load(m)
    assert list(a.month)==list(MONTH[24:]) and list(a.act)==list(c.days[c.bound[24:-1]+5].strftime('%Y-%m-%d'))
    return a
def episode(key):
    m,i=key;c=C.load(m);s,e=c.bound[i:i+2];u=s+5
    p=c.original[:e+1].copy();p[u:e]=tapes(m)['Cut'][u:e]
    h=C.trim(c,e);x=C.simulate(h,p,h.dist)
    assert max(abs(x.nav[:u+1]-c.unit.nav[:u+1]))<2e-6
    v=x.nav[s:]/x.nav[s];b=c.unit.nav[s:e+1]/c.unit.nav[s]
    return dict(market=m,month=MONTH[i],delta=v[-1]-b[-1],floor=v.min()-b.min(),
        target_changed=np.max(np.abs(p[u:e]-c.original[u:e]))>1e-10,
        account_changed=np.max(np.abs(v-b))>1e-10,orders_change=int(sum(x.i>=u)-sum((c.unit.i>=u)&(c.unit.i<e))))
def run(key):
    m,r=key;c=C.load(m);f=flags(m)
    t=c.original.copy()
    for i,yes in enumerate(f[r],24):
        if yes:
            s,e=c.bound[i:i+2]
            t[s+5:e]=tapes(m)['Cut'][s+5:e]
    result=[];orders=[];mo=[];nav={'date':c.days,'rule':r}
    for sc in A.SC:
        x=C.simulate(c,t,c.dist,sc);nav[sc]=x.nav
        a=C.fills(x).drop(columns='price');a['scenario']=sc;a['rule']=r;orders.append(a)
        for year in [2020,2022,2024]:
            k=x.days.searchsorted(str(year)+'-01-01')
            result.append(dict(market=m,rule=r,scenario=sc,year=year,
                fees=x.fee[x.i>=k].sum(),end_nav=x.nav[-1],**C.stats(x,year)))
        if sc=='base':
            for j,month in enumerate(MONTH):
                s,e=c.cal[j:j+2]
                mo.append(dict(market=m,rule=r,month=month,logret=np.log(x.nav[e]/x.nav[s])))
    return result,mo,pd.DataFrame(nav),pd.concat(orders)
def main():
    for m in M:flags(m);tapes(m)
    rec=[];mo=[]
    with ProcessPoolExecutor(4,mp_context=mp.get_context('fork')) as pool:
        for m in M:
            z=list(pool.map(run,[(m,r) for r in EARLY]))
            for a,b,_,_ in z:rec.extend(a);mo.extend(b)
            pack(pd.concat([a[2] for a in z]),'nav_ad04c_'+m)
            pack(pd.concat([a[3] for a in z]),'orders_ad04c_'+m)
        eps=list(pool.map(episode,[(m,i) for i in range(24,82) for m in M]))
    save(rec,'early_accounts');save(mo,'early_months');save(eps,'early_episodes')
    print('AD04C 72 accounts, 174 paired episodes',flush=True)
if __name__=='__main__':main()
