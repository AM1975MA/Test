from switch56 import *
from u55 import save,O,W
def run_case(job):
    m,g,model=job
    tag=dict(market=m,group=g,model=model)
    c=e.load(m) if g=='BASE' else context(g)
    d=c.dist
    if model=='E14':t=c.original.copy()
    elif model=='UNICA':t,d=c.unica,np.full_like(d,.055)
    else:
        z=weights.query('market==@m and group==@g and model==@model').sort_values('mi')
        w=np.r_[np.full(24,np.nan),z.w.values];assert len(w)==82
        if g=='BASE':t=e.target(c,w)
        else:
            daily=w[c.mi]
            t=make(c,np.where(np.isnan(daily),1.-c.v,daily))
    accounts=[];months=[];years=[];nav=[];orders=[]
    for sc in e.STRESS:
        x=e.simulate(c,t,d,sc)
        for year in (2020,2022,2024):
            accounts.append(dict(**tag,scenario=sc,year=year,capital=x.nav[-1],**e.stats(x,year)))
        nav.append(pd.DataFrame(dict(**tag,scenario=sc,date=x.days,nav=x.nav)))
        orders.append(e.fills(x).assign(**tag,scenario=sc))
        if sc!='base':continue
        if model!='UNICA':
            ref=e.load(m).unit.nav
            np.testing.assert_allclose(x.nav[:c.start+1],ref[:c.start+1],atol=1.e-6,rtol=0.)
        logs=e.monthly(x)
        assert abs(np.expm1(logs.sum()*365.2425/(c.days[-1]-c.days[c.start]).days)-e.stats(x)['cagr'])<1.e-10
        for i,ret in enumerate(logs):
            months.append(dict(**tag,month=e.MONTH[i+24],logret=ret,ret=np.expm1(ret)))
        for year in range(2020,2027):
            a=c.cal[(year-2020)*12];b=c.cal[min(82,(year-2019)*12)];v=x.nav[a:b+1]
            years.append(dict(**tag,year=year,ret=v[-1]/v[0]-1,mdd=(v/np.maximum.accumulate(v)-1).min()))
    return pd.DataFrame(accounts),pd.DataFrame(months),pd.DataFrame(years),pd.concat(nav),pd.concat(orders)
def run():
    global weights
    weights=pd.read_csv(O/'forecasts.csv',float_precision='round_trip')
    jobs=list(weights[['market','group','model']].drop_duplicates().itertuples(index=False,name=None))
    jobs+=[(m,'BASE',mod) for m in e.M for mod in ('UNICA','E14')]+[('EU',g,'E14') for g in SETS if g!='BASE']
    for m in e.M:e.load(m)
    for g in SETS:context(g)
    with ProcessPoolExecutor(5) as pool:
        out=list(pool.map(run_case,jobs))
    for k,name in enumerate(('accounts','months','years','nav','orders')):
        a=pd.concat([z[k] for z in out],ignore_index=True)
        if k<3:save(a,name)
        else:
            a.to_csv(W/(name+'.csv.gz'),compression={'method':'gzip','mtime':0},index=False,float_format='%.14g')
            if k==3:
                b=a.query("scenario=='base'").copy();b['strategy']=b.group+'_'+b.model
                for m,h in b.groupby('market'):save(h.pivot(index='date',columns='strategy',values='nav').reset_index(),'nav_'+m)
            else:
                # The full price-bearing ledger is retained in the private bundle.
                b=a.query("scenario=='base'").drop(columns='price')
                for m,h in b.groupby('market'):save(h,'trades_'+m)
    a=pd.read_csv(O/'accounts.csv')
    key=['market','rule','scenario','year'];cols=['cagr','mdd','orders','stops','exposure','cost_pa']
    b=a.query("group=='BASE' and model not in ['LKX','LBON']").copy()
    b['rule']=b.model.str.replace('^P','',regex=True);b=b.set_index(key)
    old=e.data.read('accounts').set_index(key).loc[b.index]
    np.testing.assert_allclose(b[cols],old[cols],atol=1.e-10,rtol=0)
    z=a.query("group=='S175' and model=='E14'").set_index(['scenario','year'])
    old=e.data.read('eu_accounts').query("method=='S' and universe=='PLUS' and omit=='-'").set_index(['scenario','year']).loc[z.index]
    np.testing.assert_allclose(z[cols],old[cols],atol=1.e-10,rtol=0)
    print(len(jobs),'x',len(e.STRESS),'PASS, reconciliation',a.error.max())
    print(a.query("year==2022 and scenario=='base'")[['market','group','model','cagr','mdd','orders','stale','blocked']].to_string(index=False))
if __name__=='__main__':run()
