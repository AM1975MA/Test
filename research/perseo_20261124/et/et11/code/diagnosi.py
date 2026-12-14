from conto11 import *
def hold(m):
    imposta('D2')
    c,f,a=features(m,'main')
    p=pd.read_csv(R/'D2_parametri.csv',float_precision='round_trip')
    p=p[p.month.eq('2025-01-01')].set_index('feature').loc[['intercept']+PRE]
    mu,sd=[p[k].values[1:] for k in ('center','scale')]
    b=p[CLASSES].to_numpy()
    prob=predict(np.stack([f[k] for k in PRE],axis=-1),mu,sd,b)
    alt=prob[:,:,0]-prob[:,:,2]
    alt[~(c.sig>0)]=np.nan
    now=npz(R/f'D2_{m}_freno.npz')['score']
    alt[c.days<'2025-01-01']=now[c.days<'2025-01-01']
    jan=(c.days>='2025-01-01')&(c.days<'2025-02-01')
    np.testing.assert_allclose(alt[jan],now[jan],atol=1.e-10,rtol=0,equal_nan=True)
    return alt
def counter(m):
    rows=[];orders=[];daily=[]
    past=npz(R/f'storico_{m}_freno.npz')['score']
    for name,pred,th in [('F8_09',None,.09),('F8_11',None,.11),('stima_storica',past,.1),('congelato_2025',hold(m),.1)]:
        x=scenario('D2',m,'F8','base',alternate=pred,threshold=th)
        i=x.c.days.searchsorted('2025-01-01')
        rows.append(dict(market=m,rule=name,from2025=x.nav[-1]/x.nav[i]-1,**metrics(x)))
        daily.append(pd.DataFrame(dict(market=m,rule=name,date=x.c.days,nav=x.nav)))
        orders.append(x.f.assign(market=m,rule=name))
    return rows,orders,daily
def decompose(m):
    close=[];cost=[];shares=[];breach=[];observations=[]
    for rule in CORE+['ET07']:
        x=scenario('D2',m,rule,'base')
        q=x.q;days=x.c.days;i=x.c.start
        who=pd.Index(q['tickers']);P=q['O'];start=x.nav[:-1];ret=x.nav[1:]/start-1
        weights=x.a['quantity'][:-1]*P[:-1]/start[:,None]
        f=x.f;h=days.get_indexer(f.date);j=who.get_indexer(f.ticker)
        fee=np.bincount(h,weights=f.fee,minlength=len(ret))/start
        flow=x.a['quantity'][:-1]*(P[1:]-P[:-1])/start[:,None]
        np.add.at(flow,(h,j),-(f.notional.values/f.price.values)*(f.price.values-P[h,j])/start[h])
        assert np.max(abs(ret+fee-flow.sum(1)))<1.e-10
        gross=np.log1p(ret+fee)
        scale=np.divide(gross,ret+fee,out=np.ones(len(ret)),where=abs(ret+fee)>1.e-13)
        contrib=flow*scale[:,None]
        assert np.max(abs(contrib.sum(1)-gross))<1.e-10
        w=weights.copy()
        after=f.kind.eq('STOP').to_numpy()
        np.add.at(w,(h[after],j[after]),-f.notional.values[after]*P[h[after],j[after]]/f.price.values[after]/start[h[after]])
        danger=x.d[:-1]*w
        for k in np.flatnonzero((danger>.04125+1.e-7).any(1)&(days[:-1]>=BEGIN)):
            t=np.argmax(danger[k]);breach.append(dict(market=m,rule=rule,date=days[k],ticker=who[t],weight=w[k,t],plan=x.t[k,t],risk=danger[k,t]))
        for ev in x.st:
            k=ev['signal_index'];j0=who.get_loc(ev['ticker'])
            if k>=i:observations.append(dict(market=m,rule=rule,date=days[k],ticker=who[j0],target=x.t[k,j0],weight=w[k,j0],
                distance=ev['threshold'],opening_gap=P[k,j0]/q['PC'][k,j0]-1,open_stop=ev['opening_breach'],new_buy=ev['newly_bought_quantity']>1.e-10,
                overrun=ev['quantity']*10000*max(ev['barrier']-ev['raw_price'],0)/x.nav[k]))
        for t in range(len(who)-2):
            wt=w[i:,t]
            if wt.max()<=1.e-9:continue
            shares.append(dict(market=m,rule=rule,ticker=who[t],active=(wt>1.e-8).sum(),mean_weight=wt.mean(),max_weight=wt.max(),gross_log=contrib[i:,t].sum(),
                gross_log_2026=contrib[days[:-1]>='2026-01-01',t].sum()))
        for year in [2025,2026,2027]:
            k=min(days.searchsorted(f'{year}-01-01'),len(days)-1)
            y=(days[k]-days[i]).days/365.2425
            nr=np.log(x.nav[k]/x.nav[i]);gr=gross[i:k].sum()
            cost.append(dict(market=m,rule=rule,until=days[k],years=y,net_annual_log=nr/y,gross_annual_log=gr/y,fee_log=(gr-nr)/y,cagr=np.expm1(nr/y),
                             first=days[i],risk_over_days=(danger[i:k]>.04125+1.e-7).any(1).sum(),max_nominal=danger[i:k].max(),positions=len(w[i:k])))
        if rule=='UNICA':
            loc=np.flatnonzero(q['events'] & (days>=BEGIN))
            # The last date may precede the terminal valuation. Only complete plan pairs enter.
            for k,e in zip(loc[:-1],loc[1:]):
                ids=np.array([q['d1'][0,k],q['d2'][0,k]])
                assert len(set(ids))==2
                okay=all(np.all(q['observed'][u,ids]&np.isfinite(x.b['volume'][u,ids])&(x.b['volume'][u,ids]>0)) for u in (k,e))
                px=P[e,ids]/P[k,ids]-1
                wplan=read(D/'piani.csv').query('market==@m').set_index('date').loc[days[k]]
                w0=wplan.weight_a;fav=0 if w0>.5 else 1;favret=px[fav];other=px[1-fav]
                close.append(dict(market=m,date=days[k],end=days[e],a=who[ids[0]],b=who[ids[1]],share_a=w0,
                     favorite=who[ids[fav]],spread=favret-other,tilt_net_of_equal=(w0-.5)*(px[0]-px[1]),confirmed=abs(w0-.5)>.24,usable=okay))
    return cost,shares,breach,observations,close
if __name__=='__main__':
    with ProcessPoolExecutor(max_workers=3) as pool:
        a=list(pool.map(counter,MARKETS));b=list(pool.map(decompose,MARKETS))
    for j,f in enumerate(['prove_extra.csv','ordini_extra.csv.gz','serie_extra.csv.gz']):
        vals=sum([x[j] for x in a],[])
        save(pd.DataFrame(vals) if j==0 else pd.concat(vals),f)
    for j,f in enumerate(['costi.csv','titoli.csv','oltre_soglia.csv','stop.csv','coppie.csv']):save(pd.DataFrame(sum([x[j] for x in b],[])),f)
