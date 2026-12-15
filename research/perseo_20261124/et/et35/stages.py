"""Separate active allocation, suspensions, common exposure, stops and transaction costs on identical prior balances."""
from accounts import *
def stage(job):
    m,name,layer=job;c=load(m);w=policy(m,name,2022)
    k=c.bound[24];t=target(c,w,style=layer if layer in ('raw','reserve') else 'full')
    t[:k]=c.original[:k]
    # Only switch the specified layers from the first tradable plan of 2022.
    risk=layer not in ['raw','reserve','trail']
    stop=layer in ('full','free')
    patch=f"""
        if k=={k}:
            risk_on={risk}
            fast_stop={stop}
            if {layer=='free'}:
                broker['ticket']=broker['impact']=0.
"""
    src=capture().replace('        reentry_count=0;',patch+'\n        reentry_count=0;')
    eng=types.FunctionType(generate.__code__,dict(generate.__globals__,capture=lambda:src))()
    code=inspect.getsource(simulate)
    old='assert np.max(abs(fee-1-abs(v)*(bps/10000 if rate is None else rate[i,j])))<1e-7'
    assert old in code
    code=code.replace(old,"assert np.max(abs(fee-np.where((i>=start)&free_of_cost,0.,1.+abs(v)*bps/1.e4)))<1e-7")
    ctx=dict(simulate.__globals__,engine=eng,start=k,free_of_cost=layer=='free')
    exec(compile(code,'<ET39>','exec'),ctx)
    x=ctx['simulate'](c,t,c.dist)
    assert np.max(abs(x.nav[:k+1]-c.unit.nav[:k+1]))<1e-6
    if not stop: assert x.l[k:,8].sum()==0
    if layer=='full':assert np.max(abs(x.nav-simulate(c,t,c.dist).nav))<1e-6
    return dict(market=m,rule=name,layer=layer,**stats(x))
def opportunity(m):
    c=load(m);ar=np.load(P/'et20/dati'/f'{m}.npz');dates=pd.DatetimeIndex(ar['dates']);nm=pd.Index(ar['names']);op=ar['open']
    rose=pd.read_csv(P/'sviluppo/risultati/t00_rosa.csv',parse_dates=['date','prior','rank_known','plan_known']);out=[]
    for i in range(24,82):
        st,en=c.bound[i:i+2];t=c.days[st];h=rose[(rose.market==m)&(rose.date==t)]
        assert (h[['rank_known','plan_known','prior']]<t).all().all()
        pair=c.names[c.ids[st]].tolist();assert set(h[h.slot.notna()].ticker)==set(pair)
        pool=h[h.in10].sort_values('position');names=pool.ticker.tolist()
        assert len(names)==10
        jj=nm.get_indexer(pair+names);assert min(jj)>=0
        a,b=op[np.ix_(dates.get_indexer([t,c.days[en]]),jj)]
        r=np.where((b>0)&(a>0),np.log(b/a),np.nan)
        def rank(v):return np.nan if not np.isfinite(v) else ((v>r[2:])+.5*(v==r[2:])).sum()/np.isfinite(r[2:]).sum()
        out.append(dict(market=m,month=MONTH[i],fav=pair[0],other=pair[1],events=((c.ev>=st)&(c.ev<en)).sum(),
          fallback=h.archive_fallback.any(),slots=len(set(pool.family)),n=np.isfinite(r[2:]).sum(),pair_n=np.isfinite(r[:2]).sum(),fav_r=r[0],other_r=r[1],pair_abs=abs(r[0]-r[1]),fav_rank=rank(r[0]),other_rank=rank(r[1]),rose_mean=np.nanmean(r[2:]),rose_sd=np.nanstd(r[2:]),rose_iqr=np.nanquantile(r[2:],.75)-np.nanquantile(r[2:],.25),pairgap=np.mean(r[:2])-np.nanmean(r[2:]),coverage=pool.volume_prev_ok.sum()))
    return out
if __name__=='__main__':
    save(sum([opportunity(m) for m in M],[]),'opportunity')
    with ProcessPoolExecutor(7) as pool:
        out=list(pool.map(stage,product(M,['pooled','E14','fixed_mean','Solo'],['raw','reserve','trail','risk','full','free'])))
    save(out,'layers')
    a=get('layers').pivot(index=['market','layer'],columns='rule',values='cagr')
    a['net']=a.pooled-a.E14;a['timing']=a.pooled-a.fixed_mean
    print(a)
