"""Audit where each most adverse intervention first affects later exposures and accumulated returns."""
from simula import *

def replay(m):
    p=plans(m)
    row=pd.read_csv(OUT/'omissioni.csv',parse_dates=['date','end']).query('arm=="Insieme" and market==@m').nsmallest(1,'contribution').iloc[0]
    pk,u=c.controls(m)[0]['UNICA']
    t=adjust(pk,u,p,'Insieme')
    i=pk.days.get_loc(row.date);j=pk.days.get_loc(row.end)
    omitted=t.copy()
    omitted[i:j]=u[i:j]
    a=c.run_native(pk,t,'base');b=c.run_native(pk,omitted,'base')
    for r in (a,b):
        q=r['q']
        px=pd.DataFrame(q['O'],index=pk.days,columns=q['tickers'])
        rec=c.reconcile(px,r['fills'],15)
        assert np.max(abs(rec['nav']-r['nav'].values))<1.e-7
    log=np.log(a['nav']/b['nav'])
    assert abs(log.loc[row.end]-row.log_at_end)<1.e-11 and abs(log.iloc[-1]-row.log_final)<1.e-11
    z=pd.DataFrame(dict(market=m,omitted=row.date,end=row.end,date=pk.days,
        log_diff=log.values,variation=log.diff().values))
    for label,r in [('joint',a),('skip',b)]:
        ar=r['book']['ledger']
        z[label+'_nav']=r['nav'].values
        z[label+'_multiplier']=ar[:,1]
        z[label+'_stops']=ar[:,8].astype(int)
        z[label+'_rebalance']=ar[:,3].astype(int)
    return z.iloc[i:].copy()
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:out=pd.concat(pool.map(replay,M),ignore_index=True)
    save(out,'B_tracce',True)
    print(out[out.market.eq('USA')].head(29).tail(13).to_string(index=False))
