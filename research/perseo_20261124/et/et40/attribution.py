from books import *
@lru_cache(maxsize=1)
def inputs45():
    a=frame().query("alt=='real'").sort_values(['month','market'])
    return a
def abl(tag):
    a=inputs45()
    if tag=='USonly':cols=REG[:-1]
    elif tag=='EUonly':cols=REG[-1:]
    elif tag=='K':cols=[]
    elif tag=='KX':cols=REG
    else:cols=[s for s in REG if s!=tag]
    rows=[]
    for i in range(24,82):
        tr=a[a.mi<i-1];obs=a[a.mi==i]
        assert tr.end.max()<obs.date.min()
        z,_=fit(tr,obs,'KX',FEAT+cols,True)
        for o,(w,d,p,av,bv) in zip(obs.itertuples(),z):
            rows.append(dict(mode=tag,market=o.market,month=MONTH[i],weight=w,mse=(d-o.diff)**2,brier=(p-o.event)**2,actual=o.event,prob=p))
    return rows
def replay(job):
    m,tag,shift,z=job
    c=load(m);w=np.full(82,np.nan);w[24:]=z
    x=simulate(c,target(c,w),c.dist)
    assert np.max(abs(x.nav[:c.bound[24]+1]-c.unit.nav[:c.bound[24]+1]))<1e-6
    D=inputs45().query('market==@m and mi>=24').D.values
    losses=np.maximum(0,D)**2*(1-2*z)**2+np.minimum(0,D)**2*(2*z)**2
    logs=monthly(x)-monthly(c.unit)
    return dict(market=m,mode=tag,shift=shift,weight=z.mean(),loss=losses.mean(),before24=logs[:24].sum(),after24=logs[24:].sum(),trim3log=np.sort(logs)[:-3].sum(),**stats(x))
def run():
    for m in M:load(m)
    inputs45()
    with ProcessPoolExecutor(7) as pool:
        a=pd.DataFrame(sum(list(pool.map(abl,REG+['USonly','EUonly','K','KX'])),[]))
        write40(a,'indicators_monthly');jobs=[]
        for (m,tag),g in a.groupby(['market','mode']):
            w=g.weight.values
            jobs.append((m,tag,0,w))
            if tag in ['KX','K']:
                assert np.max(abs(w-forecast()[tag,m,False]))<1e-10
            if tag=='KX':
                jobs.append((m,'mean',0,np.full(58,w.mean())))
                for j in range(1,58):jobs.append((m,'rotation',j,np.roll(w,j)))
        results=pd.DataFrame(pool.map(replay,jobs))
    write40(results,'calendars')
    summary=[]
    for m,g in results.groupby('market'):
        z=g[~g['mode'].isin(['rotation'])].set_index('mode')
        rot=g[g['mode']=='rotation'];b=z.loc['KX']
        print(m,'KX better than',int((rot.cagr<b.cagr).sum()),'shifts on CAGR and',int((rot.loss>b.loss).sum()),'on loss')
        for tag,r in z.iterrows():
            sig=a[(a.market==m)&(a['mode']==tag)]
            summary.append(dict(market=m,mode=tag,cagr=r.cagr,mdd=r.mdd,weight=r.weight,loss=r.loss,
                delta_from_KX=r.cagr-b.cagr,delta_from_K=r.cagr-z.loc['K','cagr'],rel_error=r.loss/b.loss-1,
                rel_error_vs_K=r.loss/z.loc['K','loss']-1,mse=sig.mse.mean(),brier=sig.brier.mean(),
                rotations_beaten=int((rot.cagr<r.cagr).sum()),rotations_loss=int((rot.loss>r.loss).sum())))
    write40(summary,'indicators')
    print(read40('indicators').query("market=='EU'").round(5).to_string(index=False))
if __name__=='__main__':run()
