"""Functions from U93 and C01, unchanged."""
import numpy as np
import pandas as pd
INITIAL=10000.

def delayed(q,tape):
    q=q.copy()
    cash=len(q['tickers'])-2
    for field,initial in [('d1',cash),('d2',cash),('weights',.5)]:
        q[field]=np.column_stack((np.full(1,initial),q[field][0,:-1][None,:]))
    for field,initial in [('events',False),('risk_mode',0),('g',1.),('cooldown_rule',0),('recovery',False)]:
        q[field]=np.r_[initial,q[field][:-1]]
    # These three enter the engine with its own one-day lag. One extra open makes it two.
    for field in ('gap','ud1','uneg'):
        q[field]=np.concatenate([np.zeros_like(q[field][:1]),q[field][:-1]])
    initial=np.zeros(tape.shape[1]);initial[cash]=1
    return q,np.vstack((initial,tape[:-1]))

def equity_check(q,book,trades,stops,bps):
    dates=pd.DatetimeIndex(q['dates'])
    names=pd.Index(q['tickers'])
    fills={(s['signal_index'],s['ticker']):s['fill_price'] for s in stops}
    change=np.zeros_like(q['O']);cashflow=np.zeros(len(dates))
    rows=[]
    for trade in trades:
        k=trade['index'];t=trade['ticker'];j=names.get_loc(t)
        x=trade['signed_notional_eur'];cost=trade['cost_eur']
        price=fills[k,t] if trade['kind']=='STOP' else q['O'][k,j]
        assert q['observed'][k,j] and ('CASH_' not in t)
        assert x<0 or j in (q['d1'][0,k],q['d2'][0,k]),(dates[k],t)
        assert np.isclose(cost,1+abs(x)*bps/10000,rtol=1e-12,atol=1e-9)
        change[k,j]+=x/price;cashflow[k]-=x+cost
        rows.append((dates[k],t,trade['kind'],price,x,cost))
    cash=10000+cashflow.cumsum()
    qty=change.cumsum(axis=0)
    if '_u93_reset' in q:
        k=q['_u93_reset']
        old=cash[k-1]+qty[k-1]@q['O'][k]
        cash[k:]=cash[k-1]*(10000/old)+cashflow[k:].cumsum()
        qty[k:]=qty[k-1]*(10000/old)+change[k:].cumsum(axis=0)
    equity=np.r_[10000.,cash[:-1]+(qty[:-1]*q['O'][1:]).sum(axis=1)]
    if '_u93_reset' in q:
        equity[q['_u93_reset']]=10000.
    reference=book['ledger'][:,0]*10000.
    err=np.max(abs(equity-reference))
    assert err<2e-5 and cash.min()>-2e-5 and qty.min()>-1e-6,(err,cash.min(),qty.min())
    orders=pd.DataFrame(rows,columns=['date','ticker','kind','price','notional','fee'])
    return equity,orders,err

def reconcile(px, fills, bps):
    """Signed transactions only. NO second deduction for estimated charges."""
    i = px.index.get_indexer(fills.date)
    j = px.columns.get_indexer(fills.ticker)
    notional = fills.notional.to_numpy()
    fee = fills.fee.to_numpy()
    price = fills.price.to_numpy()
    if (i < 0).any() or (j < 0).any() or (i >= len(px)-1).any():
        raise ValueError('Evento fuori calendario')
    if not ((price > 0) & np.isfinite(price) & (notional != 0)).all():
        raise ValueError('Eseguito non valido')
    if not np.allclose(fee, 1 + np.abs(notional)*bps/1e4, atol=1e-8, rtol=0.):
        raise ValueError('Errore di costo o ticket')
    movement = np.zeros(px.shape)
    np.add.at(movement, (i, j), notional / price)
    qty = movement.cumsum(axis=0)
    cash = INITIAL - np.bincount(i, notional + fee, minlength=len(px)).cumsum()
    nav = np.r_[INITIAL, cash[:-1] + (qty[:-1] * px.to_numpy()[1:]).sum(axis=1)]
    if not (np.isfinite(nav).all() and (nav > 0).all()):
        raise ValueError('Arresto per NAV non positivo o mancante')
    if cash.min() < -1e-7 or (qty < -1e-7).any() or ((qty > 1e-7).sum(1) > 2).any():
        raise ValueError('Cassa, quantità o numero di posizioni incompatibile')
    return dict(quantity=qty, cash=cash, nav=nav)
