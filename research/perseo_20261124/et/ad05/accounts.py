"""Continuous D2 full replay, controls and attribution."""
from shared import *
from forecast import RULES
from concurrent.futures import ProcessPoolExecutor
import multiprocessing as mp
ALL=['E14','UNICA','Live']+RULES
def masks(c):
    m=c.m
    d=get('decisions_'+m+'.csv.gz')
    t=d.t.to_numpy()
    u=t+1
    assert (c.days[t].astype(str)==d.date).all()
    assert (MONTH[c.mi[t]]==d.month).all()
    # If a new monthly plan has arrived it supersedes the old proposal.
    valid=(u<c.n-1)&(c.mi[t]==c.mi[u])
    out={}
    for rule in RULES:
        active=np.zeros(c.n,bool)
        active[u[valid]]=d.loc[valid,rule].to_numpy(bool)
        out[rule]=active
    live=np.zeros(c.n,bool)
    f=get('early_forecasts',True)
    for r in f[f.market==m].itertuples():
        i=list(MONTH).index(r.month)
        s,e=c.bound[i:i+2]
        assert str(c.days[s+5].date())==r.act
        if r.Live:live[s+5:e]=True
    out['Live']=live
    return out
def holdings(c,r):
    if r=='UNICA':return c.unica,np.full_like(c.dist,.055)
    if r=='E14':return c.original,c.dist
    return np.where(c.switch[r][:,None],c.cut,c.original),c.dist

def one(args):
    m,rule=args
    c=C.load(m)
    t,d=holdings(c,rule)
    rows=[];months=[];checks=[];orders=[];audit=[]
    nav=pd.DataFrame({'date':c.days,'rule':rule})
    if rule not in RULES:
        label='ad04c' if rule=='Live' else 'ref'
        saved=get('nav_'+label+'_'+m+'.csv.gz',True)
        saved=saved[saved.rule==rule]
        original=get('orders_'+label+'_'+m+'.csv.gz',True)
        assert np.array_equal(c.days.astype(str),saved.date.values)
    for sc in SC:
        x=C.simulate(c,t,d,sc)
        nav[sc]=x.nav
        o=C.fills(x).drop(columns='price').assign(rule=rule,scenario=sc)
        orders.append(o)
        if rule not in RULES:
            err=max(abs(saved[sc].values-x.nav))
            old=original[(original.rule==rule)&(original.scenario==sc)].reset_index(drop=True)
            old.date=pd.to_datetime(old.date)
            pd.testing.assert_frame_equal(old[o.columns],o,atol=1.e-7,rtol=0.)
            assert err<2e-6
            checks.append(dict(market=m,rule=rule,scenario=sc,orders=len(o),max_diff=err))
        for yr in (2020,2022,2024):
            k=c.days.searchsorted(str(yr)+'-01-01')
            rows.append(dict(market=m,rule=rule,scenario=sc,year=yr,fees=sum(x.fee[x.i>=k]),
                             end_nav=x.nav[-1],**C.stats(x,yr)))
        for mo,lr in zip(MONTH[24:],C.monthly(x)):
            months.append(dict(market=m,rule=rule,scenario=sc,month=mo,log_return=lr))
        if sc=='base' and rule in RULES:
            for i,mo in enumerate(MONTH[24:],24):
                s,e=c.bound[i:i+2]
                active=c.switch[rule][s:e]
                switch=np.diff(active.astype(int),prepend=0)
                for k in np.flatnonzero(switch)+s:
                    action=(x.i==k)&(o.kind.to_numpy()=='REBALANCE')
                    audit.append(dict(market=m,rule=rule,month=mo,t=k-1,signal=c.days[k-1],execution=c.days[k],
                        change='cut' if switch[k-s]>0 else 'back',days_left=e-k,
                        target_diff=np.abs(c.cut[k]-c.original[k]).sum()/2,
                        rebalance_orders=action.sum(),fees=x.fee[action].sum(),blocked=x.l[k,11]))
    return rows,months,checks,nav,pd.concat(orders),audit

def main():
    for m in M:
        c=C.load(m);c.cut=reduced(c);c.switch=masks(c)
    results=[];months=[];checks=[];actions=[]
    with ProcessPoolExecutor(5,mp_context=mp.get_context('fork')) as pool:
        for m in M:
            for group,rules in [('main',['Percorso','Stato']),('test',['SoloValore','Blocco']),('ref',['E14','UNICA','Live'])]:
                nav=[];orders=[]
                for a,b,ch,n,o,ac in pool.map(one,[(m,r) for r in rules]):
                    results.extend(a);months.extend(b);checks.extend(ch);actions.extend(ac)
                    nav.append(n);orders.append(o)
                if group!='ref': # Identical comparator histories are already in AD04
                    save(pd.concat(nav),'nav_'+group+'_'+m+'.csv.gz')
                    save(pd.concat(orders),'orders_'+group+'_'+m+'.csv.gz')
            print(m,'ok',flush=True)
    save(results,'accounts')
    save(months,'monthly.csv.gz')
    save(checks,'controls')
    save(actions,'changes')
if __name__=='__main__':main()
