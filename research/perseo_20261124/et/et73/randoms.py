"""ET75. Uniformly choose k different dates in each trial, then run a continuous ledger."""
from base import *
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
C=engine()
D={}
def prep(m):
    z=get('forecast').query('market==@m').sort_values('mi').reset_index(drop=True)
    k=int(z.DUE.sum())
    if k==0 or k==len(z):return []
    c=C.load(m)
    mask,_=old.periods(m,c)
    assert list(z.month)==list(C.MONTH[24:])
    D[m]=c,mask,C.target(c,np.full(82,.75)),z
    rng=np.random.default_rng([751216,M.index(m)])
    return [(m,'random',j,np.sort(rng.choice(len(z),k,replace=False)),'base') for j in range(1000)]
def run(job):
    m,kind,j,ids,sc=job
    c,mask,b,z=D[m]
    act=np.zeros(82,dtype=bool);act[24+ids]=True
    t=c.original.copy();take=act[c.mi]&mask
    t[take]=b[take]
    x=C.simulate(c,t,c.dist,sc)
    assert x.err<2e-6
    key=f'{m}_{kind}_{j:04d}_{sc}'
    record=dict(code=key,market=m,kind=kind,trial=j,scenario=sc,selected=np.array_equal(np.flatnonzero(z.DUE),ids),
                choices='|'.join(z.month.iloc[ids]),terminal=x.nav[-1],**C.stats(x))
    # Store dates as indices in the market-specific calendar. No raw quotes.
    orders=pd.DataFrame(dict(code=key,day=x.i,ticker=c.names[x.j],category=[a['kind'] for a in x.tr],notional=x.v,fee=x.fee))
    return record,x.nav,orders
if __name__=='__main__':
    jobs=sum([prep(m) for m in M],[])
    records=[];result=[]
    with ProcessPoolExecutor(6,mp_context=mp.get_context('fork')) as pool:
        for i,(r,v,o) in enumerate(pool.map(run,jobs,chunksize=4)):
            records.append(r);result.append((v,o))
            if i%200==0:print('ET75',i+1,'/',len(jobs))
    z=pd.DataFrame(records)
    assert z.code.is_unique
    save(z,'random_accounts')
    rows=[]
    for m in D:
        ix=z.index[z.market==m]
        a=z.loc[ix]
        assert len(a)==1000
        for rule in ['DUE','NETTO','E14','UNICA','PARI']:
            sel=get('accounts').query("year==2022 and scenario=='base' and market==@m and rule==@rule").iloc[0]
            best=a.cagr>=sel.cagr-1e-10
            safe=a.mdd>=sel.mdd-1e-10
            rows.append(dict(market=m,rule=rule,n=len(a),observed=sel.cagr,mdd=sel.mdd,at_least=best.sum(),both=(best&safe).sum(),
                tail=best.mean(),median=a.cagr.median(),mean=a.cagr.mean(),p05=a.cagr.quantile(.05),p95=a.cagr.quantile(.95)))
        c=D[m][0]
        save(pd.DataFrame(dict(day=np.arange(c.n),date=c.days)),f'calendar_{m}')
        # Storage in wide CSV also permits direct inspection without object deserialization.
        for n,start in enumerate(range(0,len(ix),32)):
            use=ix[start:start+32]
            nv=pd.DataFrame({z.code[i]:result[i][0] for i in use})
            nv.insert(0,'day',np.arange(c.n))
            pack(nv,f'checknav_{m}_{n:02d}')
            pack(pd.concat([result[i][1] for i in use],ignore_index=True),f'checkorders_{m}_{n:02d}')
    save(rows,'random')
    print(pd.DataFrame(rows).to_string(index=False),flush=True)
