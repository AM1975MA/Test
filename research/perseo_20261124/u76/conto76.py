"""Simulate fractional orders, cash and stop fills from the first trading day."""
from collections import defaultdict
import numpy as np
import pandas as pd
from selection import opportunity


def reserve_plans(plans,hist,active,dates):
    schedule={}; records=[]; alternatives=[]
    for p in plans:
        d=p['day']; k=dates.get_loc(d)
        legs=active.get(k,[])
        history=hist.loc[hist.index<d]
        fraction=0.; name=None; correlation=np.nan
        confirmed=False; top=p['table']['rank'].le(10)
        if len(legs)==2:
            obs=history[legs].tail(64).pct_change(fill_method=None).iloc[1:].dropna()
            if len(obs)>=50:
                correlation=obs.iloc[:,0].corr(obs.iloc[:,1])
            confirmed=all(top.get(t,False) for t in legs)
            if correlation>=.8 and not confirmed:
                fraction=.5
                name,choices=opportunity(history,p['table'],legs)
                alternatives.append(choices.rename_axis('ticker').reset_index().assign(date=d))
        schedule[k]=(fraction,name)
        records.append(dict(date=d,known=p['known'],score_date=p['score_date'],us_score_date=p['us_date'],
                       us_a=p['src'][0],us_b=p['src'][1],first=p['pair'][0],second=p['pair'][1],
                       reason_a=p['reason'][0],reason_b=p['reason'][1],both_failed=p['both_failed'],
                       fallback=p['base_reserve'] if p['both_failed'] else None,defensive_candidate=p['base_reserve'],
                       effective_pair='|'.join(legs),corr=correlation,confirmed=confirmed,
                       reserve_fraction=fraction,reserve=name))
    return schedule,records,alternatives


def settle(value,held,prices,core_weights,fraction,reserve,reset,res_qty,res_cash,fee):
    # Costs are on the net ETF orders across both mandates.
    def allocation(net):
        cash_lock=net*fraction if reset and reserve<0 else (0. if reset else res_cash)
        units = net*fraction/prices[reserve] if reset and reserve>=0 else (0. if reset else res_qty)
        sleeve = units*prices[reserve] if reserve>=0 else 0.
        desired = max(0.,net-cash_lock-sleeve)*core_weights
        if reserve>=0:
            desired[reserve]+=sleeve
        return desired,cash_lock,units
    net=value
    for _ in range(50):
        target,locked,qty=allocation(net)
        delta=target-held*prices
        active=abs(delta)>1e-10*value
        cost=active.sum()+abs(delta[active]).sum()*fee
        if abs(value-cost-net)<1e-8:
            return target/prices,net-target.sum(),locked,qty,delta,active
        net=value-cost
    raise ArithmeticError('Order budget did not converge')


def run_account(q,book,bank,dates,plans,live,schedule,fee,enabled):
    names=pd.Index(q['tickers']); n=len(names)-2
    native=defaultdict(list); stops=defaultdict(list)
    for r in bank['kwargs']['broker_log']:
        if r['kind']=='REBALANCE':
            native[r['index']].append(r)
    for r in bank['kwargs']['event_log']:
        stops[r['signal_index']].append(r)
    positions=np.zeros(n);cash=10000.
    base_pos=np.zeros(n);base_cash=10000.
    res_cash=0.;res_qty=0.; current=(0.,None);desired=current
    plans_by_day={p['day']:p for p in plans}
    veto={pd.Timestamp(r['date']):r for r in live.layer.logs}
    has_pending=False; mandates={}; daily=[]; orders=[];max_error=0.;deferred=0
    def add_order(day,t,kind,amount,price,why):
        ticker=names[t]
        if amount>0 and why is None:
            raise AssertionError(('unexplained purchase',day,ticker))
        origin,stamp,role = why if why else (None,None,'exit')
        if amount>0 and not (pd.Timestamp(stamp)<day and pd.Timestamp(origin)<=day):
            raise AssertionError('Purchase with inadmissible information date')
        orders.append(dict(date=day,ticker=ticker,kind=kind,notional=amount,price_adjusted=price,
                    units=amount/price,cost=1+abs(amount)*fee,decision=origin,score_date=stamp,reason=role,
                    post_units=positions[t],price_convention='open' if kind=='rebalance' else 'stop',
                    position_fraction_of_opening_nav=positions[t]*price/opening))
    for k,day in enumerate(dates):
        prices=q['O'][k,:n]; obs=q['observed'][k,:n]
        opening=positions@prices+cash
        core_opening=base_pos@prices+base_cash
        max_error=max(max_error,abs(core_opening-10000*book['ledger'][k,0]))
        daily.append(dict(date=day,nav=opening,core_nav=core_opening))
        if k==len(dates)-1:
            break
        if day in plans_by_day:
            p=plans_by_day[day]
            mandates={}
            for t,why in zip(p['pair'],p['reason']):
                if t is not None:
                    mandates[t]=(day,p['score_date'],why)
            t=p['base_reserve']
            if t:
                mandates[t]=(day,p['score_date'],'ranked_fallback' if p['both_failed'] else 'ranked_defense')
            if day in veto:
                t=veto[day]['ticker']
                mandates[t]=(day,p['score_date'],'veto_'+veto[day]['action'])
            if enabled:
                desired=schedule[k]
                if desired[1]:
                    mandates[desired[1]]=(day,p['score_date'],'ranked_reserve')
        for r in native[k]:
            j=names.get_loc(r['ticker']);delta=r['signed_notional_eur']
            assert j<n and obs[j]
            base_pos[j]+=delta/prices[j]; base_cash-=delta+r['cost_eur']
        base_pos[abs(base_pos*prices)<1e-8]=0.
        base_value=base_pos@prices+base_cash
        weights=base_pos*prices/base_value
        has_core=bool(book['ledger'][k,3])
        reset=current!=desired
        if has_core or reset:
            frac,rt=desired if reset else current
            j=names.get_loc(rt) if rt else -1
            covered=(positions*prices>opening*1e-10)|(weights>1e-12)
            if j>=0:covered[j]=True
            if (covered&~obs).any():
                deferred+=1
                # A deferred core/overlay transition is retried at the next actual opening.
                has_pending=True
            else:
                has_pending=False
                result=settle(opening,positions,prices,weights,frac,j,reset,res_qty,res_cash,fee)
                positions,cash,res_cash,res_qty,delta,active=result
                for a in np.flatnonzero(active):
                    add_order(day,a,'rebalance',delta[a],prices[a],mandates.get(names[a]))
                current=desired
        elif k and has_pending:
            # Retry a skipped rebalance even when the native reference no longer has a trade.
            frac,rt=current;j=names.get_loc(rt) if rt else -1
            covered=(positions*prices>opening*1e-10)|(weights>1e-12)
            if j>=0:covered[j]=True
            if not (covered&~obs).any():
                positions,cash,res_cash,res_qty,delta,active=settle(opening,positions,prices,weights,frac,j,False,res_qty,res_cash,fee)
                for a in np.flatnonzero(active):
                    add_order(day,a,'rebalance',delta[a],prices[a],mandates.get(names[a]))
                has_pending=False
        for r in stops[k]:
            j=names.get_loc(r['ticker']);fill=r['fill_price']
            base_q=r['quantity']*10000
            base_pos[j]-=base_q;base_cash+=base_q*fill-(1.+base_q*fill*fee)
            # If native defensive units also hold the ETF its intraday stop covers primary units only.
            denom=base_pos[j]+base_q
            core_holding=positions[j]-(res_qty if current[1]==names[j] else 0.)
            sold=max(0.,core_holding*base_q/denom) if denom>0 else 0.
            if sold*fill>1e-8:
                positions[j]-=sold;cash+=sold*fill-(1+sold*fill*fee)
                add_order(day,j,'stop',-sold*fill,fill,None)
        assert cash>=-1e-6 and np.min(positions*prices)>=-1e-6
    frame=pd.DataFrame(daily)
    if max_error>2e-5:
        raise AssertionError(('native reconciliation',max_error))
    if not enabled:
        np.testing.assert_allclose(frame.nav, frame.core_nav, atol=2e-5,rtol=1e-10)
    return frame,pd.DataFrame(orders),dict(native_error=max_error,deferred=deferred)
