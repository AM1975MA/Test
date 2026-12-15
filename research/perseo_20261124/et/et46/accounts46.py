"""Run ET40's simulated order and risk engine with frozen predictions."""
from train import *
import books
def run():
    for m in M:load(m)
    a=data.read('forecasts')
    books.forecast=lambda:{(r,m,False):g.sort_values('mi').w.values for (r,m),g in a.groupby(['rule','market'])}
    frozen=books.forecast()
    books.forecast=lambda:frozen
    jobs=list(product(M,RULES+REFS,STRESS+['exclude']))
    with ProcessPoolExecutor(6) as pool:
        out=[]
        for i,v in enumerate(pool.map(books.book,jobs)):
            out.append(v)
            if (i+1)%100==0:print(i+1,flush=True)
    for k,n in enumerate(['accounts','yearly','monthly','nav','orders']):
        val=pd.DataFrame(sum([x[k] for x in out],[]))
        if n=='nav':val=val.pivot(index=['market','date'],columns='rule',values='nav').reset_index()
        data.write(val,n)
    checks=[]
    for t,keys,metrics in [('accounts',['market','rule','year','scenario'],['capital','cagr','mdd','orders','stops','cost_pa','exposure']),('monthly',['market','rule','month'],['logret','stops','blocked','stale']),('yearly',['market','rule','year'],['ret','mdd'])]:
        b=read40(t)
        b=b[b.rule.isin(BASIC+REFS)&b.scenario.ne('nojan')].set_index(keys)
        u=data.read(t).set_index(keys).loc[b.index]
        for v in metrics:
            err=abs(b[v]-u[v]).max()
            checks.append(dict(table=t,column=v,n=len(b),max_error=err))
            assert err<(1e-6 if v=='capital' else 1e-10),(t,v,err)
    data.write(checks,'parity')
    ac=data.read('accounts')
    assert len(ac)==3*len(jobs)
    print('accounts',len(jobs),'max error',ac.error.max(),'parity OK')
if __name__=='__main__':run()
