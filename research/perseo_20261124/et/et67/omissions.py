"""ET69B. Post-outcome robustness checks. No change to forecasts or weights."""
from tools67 import *
from shared import engine
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
C=engine();D={}
def prep(m):
    c=C.load(m);mask,_=periods(m,c)
    z=get('detail').query('market==@m').sort_values('mi').reset_index(drop=True)
    assert list(z.month)==list(C.MONTH[24:])
    pool=np.flatnonzero(z.MESE);active=np.flatnonzero(z.NETTO);k=len(active)
    if not k:return []
    assert set(active)<=set(pool)
    D[m]=c,mask,C.target(c,np.full(82,.75)),z
    top=z[z.MESE].sort_values(['joint_MESE','y_MESE','month'],ascending=[False,False,True]).index.values[:k]
    rng=np.random.default_rng([691216,M.index(m),1])
    jobs=[(m,'full',0,active,sc) for sc in C.SC]
    jobs+=[(m,'omit',int(i),active[active!=i],sc) for i in active for sc in C.SC]
    jobs+=[(m,'top',0,top,'base')]
    jobs+=[(m,'draw',i+1,np.sort(rng.choice(pool,k,replace=False)),'base') for i in range(1000)]
    return jobs
def run(job):
    m,kind,j,ids,sc=job
    c,mask,b,z=D[m]
    act=np.zeros(82,dtype=bool);act[24+ids]=True
    t=c.original.copy();take=act[c.mi]&mask
    t[take]=b[take]
    x=C.simulate(c,t,c.dist,sc)
    assert x.err<2e-6
    key=f'{m}_{kind}_{j:04d}_{sc}'
    record=dict(code=key,market=m,kind=kind,trial=j,scenario=sc,omitted=z.month.iloc[j] if kind=='omit' else '',
                choices='|'.join(z.month.iloc[ids]),terminal=x.nav[-1],**C.stats(x))
    # Store dates as indices in the market-specific calendar. No raw quotes.
    orders=pd.DataFrame(dict(code=key,day=x.i,ticker=c.names[x.j],category=[a['kind'] for a in x.tr],notional=x.v,fee=x.fee))
    return record,x.nav,orders
if __name__=='__main__':
    jobs=sum([prep(m) for m in M],[])
    acc=get('accounts').query('year==2022')
    records=[];result=[]
    with ProcessPoolExecutor(6,mp_context=mp.get_context('fork')) as pool:
        for i,(r,v,o) in enumerate(pool.map(run,jobs,chunksize=4)):
            records.append(r);result.append((v,o))
            if i%200==0:print('ET69B',i+1,'/',len(jobs))
    z=pd.DataFrame(records)
    assert z.code.is_unique
    save(z,'sensitivity')
    summary=[];omit=[]
    for m in D:
        ix=z.index[z.market==m]
        old=acc.query('market==@m').set_index(['scenario','rule'])
        for sc in C.SC:
            ref=old.loc[sc,'NETTO'];base=old.loc[sc,'E14']
            s=z.query('market==@m and scenario==@sc')
            f=s.loc[s.kind.eq('full')].iloc[0]
            assert abs(f.terminal-ref.end_nav)<2e-6 and abs(f.cagr-ref.cagr)<1e-10
            a=s.loc[s.kind.eq('omit')].copy()
            a['delta_E14']=100*(a.cagr-base.cagr);a['dd_E14']=100*(a.mdd-base.mdd)
            a['delta_NETTO']=100*(a.cagr-ref.cagr)
            a['flip']=np.sign(a.delta_E14)!=np.sign(ref.cagr-base.cagr)
            a['growth_pass']=a.delta_E14>=(.50 if sc=='base' else 0.)
            a['risk_pass']=a.dd_E14>=-1.
            omit.append(a[['market','scenario','omitted','cagr','mdd','delta_E14','dd_E14','delta_NETTO','flip','growth_pass','risk_pass']])
            if sc!='base':continue
            u=s[s.kind=='draw'];assert len(u)==1000
            j=s[s.kind=='top'].iloc[0]
            gain=u.cagr>=ref.cagr-1e-12;risk=u.mdd>=ref.mdd-1e-12
            summary.append(dict(market=m,n=1000,distinct=u.choices.nunique(),E14=base.cagr,NETTO=ref.cagr,top=j.cagr,top_mdd=j.mdd,
                mean=u.cagr.mean(),median=u.cagr.median(),p05=u.cagr.quantile(.05),p95=u.cagr.quantile(.95),
                at_least_CAGR=gain.sum(),at_least_DD=risk.sum(),both=(gain & risk).sum(),
                top_overlap=len(set(j.choices.split('|'))&set(f.choices.split('|')))))
        c=D[m][0]
        save(pd.DataFrame(dict(day=np.arange(c.n),date=c.days)),f'calendar_{m}')
        # Storage in wide CSV also permits direct inspection without object deserialization.
        for n,start in enumerate(range(0,len(ix),36)):
            use=ix[start:start+36]
            nv=pd.DataFrame({z.code[i]:result[i][0] for i in use})
            nv.insert(0,'day',np.arange(c.n))
            pack(nv,f'checknav_{m}_{n:02d}')
            pack(pd.concat([result[i][1] for i in use],ignore_index=True),f'checkorders_{m}_{n:02d}')
    save(pd.concat(omit),'omissions');save(summary,'random_accounts')
    print(pd.DataFrame(summary).to_string(index=False))
