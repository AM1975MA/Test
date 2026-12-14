from conto11 import *
def trading(x):
    f=x.f.copy()
    ix=x.c.days.get_indexer(f.date);jj=pd.Index(x.q['tickers']).get_indexer(f.ticker)
    f['weight_abs']=f.notional.abs()/x.nav[ix]
    f['volume']=x.b['volume'][ix,jj] if x.r not in ('mensile','origini') else np.nan
    f['has_low']=x.q['low_observed'][ix,jj]
    f['open']=x.q['O'][ix,jj]
    f['barrier']=x.q['PC'][ix,jj]*(1-x.d[ix,jj])
    f['reentry']=list(zip(ix,f.ticker))
    f['reentry']=f.reentry.isin({(e['index'],e['ticker']) for e in x.ol if e['kind']=='REENTRY'})&(f.notional>0)
    return f
def job(args):
    v,m,r,sc=args;ident=dict(version=v,market=m,rule=r,scenario=sc)
    x=scenario(*args);tab=metrics(x);ref=match(x)
    days=x.c.days;ops=trading(x)
    checks=[]
    if v=='D2' and r in CORE+['ET07'] and sc=='base':
        for stop in ['2024-06-14','2025-06-30']:
            tr=scenario(*args,cut=stop)
            diff=max(abs(x.nav[:len(tr.nav)]-tr.nav))
            pd.testing.assert_frame_equal(x.f[x.f.date<pd.Timestamp(stop)].reset_index(drop=True),tr.f,rtol=0,atol=1.e-7)
            assert diff<1.e-7
            checks.append(dict(**ident,cut=stop,error=diff,orders=len(tr.f)))
    a=x.book['ledger']
    nv=pd.DataFrame(dict(date=days,nav=x.nav,cash_after=x.a['cash'],exposure=a[:,12],blocked=a[:,11],stops=a[:,8],risk_cap=x.q['g'],shock=a[:,9]))
    return dict(**ident,**tab),ops.assign(**ident),nv.assign(**ident),checks,dict(**ident,**ref) if ref else None
def main():
    rows=[];ops=[];nv=[];checks=[];refs=[]
    tasks=list(configurations());print('percorsi',len(tasks),flush=True)
    with ProcessPoolExecutor(max_workers=6) as pool:
        for i,(tab,f,n,c,ref) in enumerate(pool.map(job,tasks,chunksize=4)):
            rows.append(tab);ops.append(f);nv.append(n);checks.extend(c)
            if ref:refs.append(ref)
            if not (i+1)%40:print(i+1,flush=True)
    save(pd.DataFrame(rows),'conti.csv')
    save(pd.DataFrame(checks),'prefissi.csv')
    save(pd.DataFrame(refs),'riproduzione.csv')
    save(pd.concat(ops),'ordini.csv.gz')
    save(pd.concat(nv),'serie.csv.gz')
    print(len(checks),len(refs),len(rows),'ok',flush=True)
if __name__=='__main__':main()
