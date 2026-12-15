from accounts import *
def decomposition(x):
    # Opening holdings P&L + actual execution impact, allocated to log increments exactly.
    c=x.c;px=c.q['O']
    q=np.zeros_like(px);np.add.at(q,(x.i,x.j),x.v/x.px);q=q.cumsum(axis=0)
    pnl=np.zeros_like(px);np.add.at(pnl,(x.i,x.j),x.v*(px[x.i,x.j]/x.px-1))
    pnl[:-1]+=q[:-1]*(px[1:]-px[:-1])
    fees=np.zeros_like(px);np.add.at(fees,(x.i,x.j),x.fee)
    net=(pnl-fees)[:-1];delta=np.diff(x.nav)
    assert np.max(abs(net.sum(1)-delta))<1e-6
    factor=np.divide(np.diff(np.log(x.nav)),delta,out=1/x.nav[:-1],where=abs(delta)>1e-8)
    a=net*factor[:,None];b=fees[:-1]*factor[:,None]
    assert np.max(abs(a.sum(1)-np.diff(np.log(x.nav))))<1e-10
    return a,b
def parse(m):
    c=load(m);out=[[] for i in range(7)];atr={}
    for name in ['UNICA','E14','pooled','90_10','Solo','history','fixed_mean','local','others','omit','return','abs']:
        y=2020 if name in ['UNICA','E14'] else 2022
        t,d=path(m,name,y);x=simulate(c,t,d);a,b=decomposition(x);atr[name]=a
        tag=dict(market=m,rule=name)
        for i,k in enumerate(MONTH):
            st,en=c.cal[i:i+2]
            prof,fees=a[st:en].sum(0),b[st:en].sum(0)
            for j in np.flatnonzero((abs(prof)+fees)>1.e-14):
                out[0].append(dict(**tag,month=k,ticker=c.names[j],net=prof[j],cost=fees[j]))
        for year in [2020,2022,2024]:
            k=c.cal[12*(year-2020)];ri=np.diff(np.log(x.nav))[k:];dd=x.nav[k:]/np.maximum.accumulate(x.nav[k:])-1;tr=dd.argmin()+k;peak=x.nav[k:tr+1].argmax()+k
            hits=[z for z in x.st if z['signal_index']>=k]
            out[1].append(dict(**tag,year=year,start=c.days[k],peak=c.days[peak],trough=c.days[tr],dd=dd.min(),best=c.days[k+ri.argmax()],maxlog=ri.max(),worst=c.days[k+ri.argmin()],minlog=ri.min(),stops=len(hits),same=sum(z['newly_bought_quantity']>1e-12 for z in hits),gaps=sum(z['opening_breach'] for z in hits),fee_log=b[k:].sum(),fee=x.fee[x.i>=k].sum()))
        if name in ['UNICA','pooled','E14','fixed_mean']:
            out[2]+=fills(x).assign(**tag).to_dict('records')
            out[3]+=pd.DataFrame(dict(**tag,date=c.days,nav=x.nav,blocked=x.l[:,11],stale=x.l[:,20])).to_dict('records')
            out[4]+=[dict(**tag,date=c.days[v['signal_index']],ticker=v['ticker'],gap=v['opening_breach'],initial=v['newly_bought_quantity']>1.e-12,locked=v['lock_until']-v['signal_index']) for v in x.st]
    for base in ['E14','fixed_mean','90_10','history']:
        a=atr['pooled']-atr[base]
        for year in [2020,2022,2024]:
            k=c.cal[12*(year-2020)];z=a[k:].sum(0)
            for j in np.flatnonzero(abs(z)>1.e-13):
                out[5].append(dict(market=m,ref=base,year=year,ticker=c.names[j],delta=z[j],without=z.sum()-z[j]))
        for i,mo in enumerate(MONTH):
            if i<24:continue
            st,en=c.cal[i:i+2]
            z=a[st:en].sum(0);j=abs(z).argmax()
            out[6].append(dict(market=m,ref=base,month=mo,delta=z.sum(),ticker=c.names[j],part=z[j]))
    return out
def omit(job):
    m,name,tickers=job;c=load(m);y=2020 if name=='E14' else 2022
    t,d=path(m,name,y)
    # Start intervention on the first trading day of 2022. Leave its portion in cash.
    jj=pd.Index(c.names).get_indexer(tickers);k=c.cal[24];assert (jj>=0).all()
    assert np.all(t[k:,jj].sum(axis=0)>0) or name in ('E14','pooled')
    t[k:,c.cash]+=t[k:,jj].sum(1);t[k:,jj]=0.
    assert np.allclose(t.sum(1),1.)
    x=simulate(c,t,d)
    assert abs(x.nav[k]-c.unit.nav[k])<1e-6
    return dict(market=m,rule=name,removed='|'.join(tickers),**stats(x))
def exclude():
    tasks=[];att=get('influence').query("year==2022 and ref=='E14'")
    for m in M:
        c=load(m);k=c.cal[24];names=set(c.names[c.ids[k:-1].flatten()]);names-=set(c.names[-2:])
        z=att.query('market==@m').sort_values('delta',ascending=False)
        cases=[[q] for q in sorted(names)]+[z.ticker.iloc[:k].tolist() for k in (2,3)]+[z.ticker.iloc[-2:].tolist()]
        tasks.extend(product([m],['E14','pooled'],cases))
    with ProcessPoolExecutor(7) as pool:
        out=list(pool.map(omit,tasks))
    save(out,'excluded')
    z=get('excluded').pivot(index=['market','removed'],columns='rule',values='cagr')
    z['delta']=z.pooled-z.E14
    print(z.groupby(level=0).apply(lambda s:s.sort_values('delta').head(4)))
def main():
    for m in M:load(m)
    with ProcessPoolExecutor(3) as pool:
        a=list(pool.map(parse,M))
    for j,f in enumerate(['by_ticker','extremes','fills','nav','stops','influence','monthly_edge']):save(sum([x[j] for x in a],[]),f)
    exclude()
if __name__=='__main__':main()
