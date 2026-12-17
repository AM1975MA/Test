import pandas as pd,numpy as np
def diagnostics(h,q,o,v,l,signal,rule,decisions,bps,start):
    ep=[];ex=[]
    n=h.names
    o=o.reset_index(drop=True).copy()
    o['i']=v.index.get_indexer(o.date);o['j']=n.get_indexer(o.ticker)
    pos=(o.i.values,o.j.values)
    assert q['observed'][pos].all()
    normal=o.kind.ne('STOP')
    np.testing.assert_allclose(o.price[normal],q['O'][pos][normal.values],atol=1.e-8,rtol=0)
    if rule=='UNICA':
        for s in o[(~normal)&(o.date>=start)].itertuples():
            after=np.flatnonzero(q['events'][s.i+1:])
            if not len(after):continue
            end=s.i+1+int(after[0]);j=s.j
            d=o[(o.j==j)&(o.i<end)]
            buy=d[(d.i>s.i)&(d.notional>0)]
            sold=-s.notional/s.price;assert sold>0
            rec=dict(market=h.m,date=s.date,ticker=s.ticker,renew=v.index[end],sold=sold,exitpx=s.price)
            ret=np.nan;cost=0
            if len(buy):
                b=buy.iloc[0];k=int(b.i);px=b.price
                cost=1+sold*px*bps/1e4
                sell=d[(d.index>b.name)&(d.notional<0)]
                e=int(sell.i.iat[0]) if len(sell) else end
                last=sell.price.iat[0] if len(sell) else q['O'][end,j]
                if not len(sell) and not q['observed'][end,j]:last=np.nan
                units=b.notional/px
                ret=1e4*(units*(last-px)-b.fee-(1+units*last*bps/1e4 if len(sell) else 0))/v.iat[k]
                rec.update(reentry=b.date,bought=units,mark=v.index[e],repx=px,markpx=last)
            else:px=q['O'][end,j] if q['observed'][end,j] else np.nan
            rec.update(exit_bp=1e4*(sold*(s.price-px)-s.fee-cost)/v.iat[s.i],reentry_bp=ret)
            ep.append(rec)
    for dt,r in signal.iterrows():
        k=v.index.get_loc(dt);j=n.get_indexer([r.buy,r.sell])
        before=h.tape[k,j];w=before.copy()
        side=decisions.loc[decisions.date==dt,'choice'].iat[0] if decisions is not None else 0
        w+=np.array([1.,-1.])*side*r.amount
        executed=l['quantity'][k,j]*q['O'][k,j]/v.iat[k]
        ex.append(dict(market=h.m,date=dt,rule=rule,choice=side,plan1=w[0],plan2=w[1],real1=executed[0],real2=executed[1],
            gap=abs(w-executed).sum(),stop=((o.i==k)&~normal).any(),observed=q['observed'][k,j].all()))
    return ep,ex
