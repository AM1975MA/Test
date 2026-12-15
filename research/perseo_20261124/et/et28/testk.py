from diversi import *
def fixed(key):
    m,k,flat=key;c=setup(m)
    x,at=trial(c,np.full(58,k),flat=flat)
    df=pd.DataFrame(at).drop_duplicates('mi')
    rec=dict(market=m,k=k,flat=flat,**stats(x),requested=df.requested.mean(),planned=df.n.mean(),eff_plan=df.eff.mean(),cor_eff=df.cor_eff.mean())
    return rec,monthly(x),[dict(market=m,k=k,flat=flat,**r) for r in at]
def frontier():
    for m in M:check(m)
    write(sum([setup(m).meta for m in M],[]),'copertura')
    with ProcessPoolExecutor(6) as pool:
        a=list(pool.map(fixed,product(M,range(1,11),[False,True])))
    write([z[0] for z in a],'frontiera')
    write([dict(market=r['market'],k=r['k'],flat=r['flat'],**dict(zip(dates,ret))) for r,ret,_ in a],'fissi_log')
    write(sum([z[2] for z in a if not z[0]['flat']],[]),'composizioni')
    return np.array([z[1] for z in a if not z[0]['flat']]).reshape(3,10,58).transpose(0,2,1)
dates=pd.period_range('2022-01','2026-10',freq='M').astype(str)
if __name__=='__main__':frontier()
