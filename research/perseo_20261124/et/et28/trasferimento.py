"""ET30. Protocollo separato di trasferimento della regola di ampiezza e stop."""
from core import *
def data(m):
    q=np.load(P/'et20/dati'/f'{m}.npz')
    d=pd.DatetimeIndex(q['dates']);end=d.searchsorted('2020-01-01')
    d=d[:end+1];names=q['names']
    px,cl,lo=[q[f][:end+1].copy() for f in ('open','close','low')]
    for x in [px,cl,lo]: x[~(x>0)]=np.nan
    lag=pd.DataFrame(cl);r=np.log(lag).diff()
    vol=r.rolling(63,min_periods=50).std().shift().values
    bench=str(np.load(et.D/'D2'/(m+'.npz'))['bm'])
    b=lag[list(names).index(bench)]
    alert=((b/b.rolling(63,min_periods=50).max()<=.92)|(b/b.shift(5)<=.95)).shift(fill_value=False).values
    dist=np.where((~alert[:,None])&np.isfinite(vol),np.clip(vol*3,.055,.12),.055)
    mark=pd.DataFrame(px).ffill().fillna(1).values
    prev=lag.ffill().shift().values
    return NS(m=m,dates=d,names=names,px=px,cl=cl,lo=lo,r=r.values,dist=dist,mark=mark,prev=prev,alert=alert)
def plans(c,external):
    a=pd.read_csv(P/'sviluppo/risultati/t00_rosa.csv')
    exclude=np.isin(c.names,a[(a.market==c.m)&(a.date>='2022-01-01')].ticker) if external else np.zeros(len(c.names),bool)
    d=c.dates;first=np.flatnonzero(~d.to_period('M').duplicated())
    offers={}
    for i in first:
        if i<127 or d[i].year<2012 or d[i].year>=2020:continue
        momentum=c.cl[i-1]/c.cl[i-127]-1
        valid=np.isfinite(momentum)&~exclude&(np.isfinite(c.r[i-126:i]).sum(0)>=120)
        if valid.sum()<10:continue
        ix=np.argsort(np.where(valid,-momentum,np.inf),kind='stable')[:10]
        cov=ledoit_wolf(np.nan_to_num(c.r[i-63:i,ix]))[0]
        k=np.argmin([cov[:j,:j].mean() for j in range(1,11)])+1
        offers[i]=(ix,k,valid.sum())
    return offers
def path(c,p,external,k,adaptive):
    start=min(p);val=10000.;cash=val;qty=np.zeros(len(c.names))
    values=[];trades=0;stops=0;blocked=0;stale=0;cost=0.;planned=[];weights=None
    for i in range(start,len(c.dates)):
        op=c.mark[i];old=qty*op;val=cash+old.sum()
        assert val>0
        values.append(val)
        if i==len(c.dates)-1:break
        if i in p:
            ix,b,n=p[i];size=k or b;planned.append(size)
            weights=np.zeros_like(qty);weights[ix[:size]]=1./size
        if weights is not None:
            required=(weights>0)|(qty>0)
            if np.isfinite(c.px[i,required]).all():
                net,fee,num=broker_cost.solve_budget(val,old,weights,1.,.0015)
                cash=0.;qty=net*weights/op;trades+=num;cost+=fee;weights=None
            else:blocked+=1
        stale+=int(((qty>0)&~np.isfinite(c.px[i])).any())
        level=c.prev[i]*(1.-c.dist[i] if adaptive else .945)
        hit=(qty>0)&np.isfinite(c.px[i])&((c.px[i]<=level)|(c.lo[i]<=level))
        if hit.any():
            sale=qty[hit]@np.minimum(op[hit],level[hit]);fee=hit.sum()+.0015*sale
            cash+=sale-fee;qty[hit]=0;stops+=hit.sum();trades+=hit.sum();cost+=fee
        assert cash>=-1.e-7
    a=np.array(values);r=a[1:]/a[:-1]-1;y=(c.dates[-1]-c.dates[start]).days/365.2425
    attr=dict(market=c.m,excluded=external,stop='ET07' if adaptive else 'fisso',k=k if k else 'Var',months=len(planned),meanK=np.mean(planned),start=c.dates[start],end=c.dates[-1])
    v=pd.Series(a,index=c.dates[start:]).groupby(c.dates[start:].to_period('M')).first()
    return dict(**attr,cagr=(a[-1]/a[0])**(1/y)-1 if len(planned)>=24 else np.nan,total=a[-1]/a[0]-1,mdd=(a/np.maximum.accumulate(a)-1).min(),
        vol=r.std(ddof=1)*np.sqrt(252),worst=r.min(),orders=trades,stops=stops,cost=cost,blocked=blocked,stale=stale),[dict(**attr,month=str(mo),logret=v0) for mo,v0 in zip(v.index,np.diff(np.log(v)))]
def runner(m):
    c=data(m);tab=[];mos=[];sets=[]
    for ext in [False,True]:
        p=plans(c,ext)
        for i,(ix,k,n) in p.items():
            sets.append(dict(market=m,excluded=ext,date=c.dates[i],prior=c.dates[i-1],universe=n,k=k,names='|'.join(c.names[ix])))
        for k in range(11):
            for ad in [False,True]:
                if p:
                    row,r=path(c,p,ext,k,ad);tab.append(row);mos.extend(r)
    return tab,mos,sets
if __name__=='__main__':
    with ProcessPoolExecutor(3) as pool:a=list(pool.map(runner,M))
    for j,key in enumerate(['trasferimento','trasferimento_mesi','trasferimento_rose']):write(sum([r[j] for r in a],[]),key)
