"""Simulate cash exits and re-entries at observed ETF opens beside a frozen U83 account."""
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import pandas as pd
import argparse
import rimbalzo
import coppia

from prepara import CACHE, HERE, MARKETS, PROJECT

RESULTS = HERE / "results"
TOL = 1e-10
FAMILIES = ("minimo", "guadagno", "mercato")
SAMPLE = ("rapido", "lento")


def signals(close, benchmark, family, recovery, lag=1):
    previous = close.shift()
    mean63 = close.rolling(63, min_periods=50).mean()
    exit_now = close.lt(previous.rolling(20, min_periods=18).min()) & close.lt(mean63)
    if family == "guadagno":
        high = close.rolling(20, min_periods=18).max()
        exit_now = high.ge(close.shift(63) * 1.10) & close.le(high * .95) & close.lt(close.ewm(span=10, adjust=False).mean())
    elif family == "mercato":
        exit_now = exit_now.mul(close[benchmark].lt(mean63[benchmark]), axis=0)
    if recovery == "rapido":
        enter = close.gt(close.ewm(span=5, adjust=False).mean()) & close.gt(previous)
    else:
        enter = close.gt(previous.rolling(10, min_periods=9).max())
    state = pd.DataFrame(np.nan, index=close.index, columns=close.columns)
    return state.mask(enter, 0.).mask(exit_now, 1.).ffill().shift(lag).fillna(0.).astype(bool)


@dataclass
class Source:
    dates: pd.DatetimeIndex
    names: pd.Index
    observed: np.ndarray
    prices: np.ndarray
    nav: np.ndarray
    weights: dict
    rebalance_fees: dict
    stops: dict
    gross: np.ndarray
    fees: np.ndarray
    parity: float


def source(market, fee, period="full"):
    root = CACHE / period / market
    nav = pd.read_csv(root / "NAV.csv.gz", parse_dates=["date"]).query("method=='U76' and bps==@fee").set_index("date").nav
    ledger = pd.read_csv(root / "ORDINI.csv.gz", parse_dates=["date"]).query("method=='U76' and bps==@fee")
    by_day = dict(tuple(ledger.groupby("date", sort=False)))
    opens = pd.read_pickle(CACHE / f"{market}_O.pkl")
    close = pd.read_pickle(CACHE / f"{market}_C.pkl")
    px = opens.fillna(close.ffill().shift()).fillna(1.).loc[nav.index].to_numpy()
    observed = opens.loc[nav.index].notna().to_numpy()
    names = opens.columns
    units = np.zeros(len(names))
    cash = 10000.
    weights, stops, rebalance_fees = {}, {}, {}
    gross = np.zeros_like(px)
    fees = np.zeros(len(nav))
    errors = []
    for i, (day, capital) in enumerate(nav.items()):
        p = px[i]
        errors.append(abs(cash + units @ p - capital))
        orders = by_day.get(day)
        if orders is not None:
            reb = orders[orders.kind == "rebalance"]
            for row in reb.itertuples():
                j = names.get_loc(row.ticker)
                assert observed[i,j] and np.isclose(row.price_adjusted, p[j], rtol=2e-10)
                units[j] = row.post_units
                cash -= row.notional + row.cost
                fees[i] += row.cost
            units[np.abs(units*p) < 1e-7] = 0.
            if len(reb):
                rebalance_fees[i] = reb.cost.sum()
                weights[i] = units * p / (cash + units @ p)
            for row in orders[orders.kind=="stop"].itertuples():
                j = names.get_loc(row.ticker)
                frac = -row.units / units[j]
                assert 0 < frac <= 1+1e-7
                stops.setdefault(i, []).append((j, min(frac,1.), row.price_adjusted))
                gross[i,j] -= row.units * (row.price_adjusted-p[j])
                units[j] = row.post_units
                cash -= row.notional + row.cost
                fees[i] += row.cost
        if i+1 < len(nav):
            gross[i] += units*(px[i+1]-p)
    assert max(errors) < .001,(market,fee,max(errors))
    np.testing.assert_allclose((gross.sum(axis=1)-fees)[:-1], np.diff(nav), atol=.0001, rtol=1e-8)
    return Source(nav.index, names, observed, px, nav.to_numpy(), weights, rebalance_fees, stops, gross, fees, max(errors))


def simulate(src, defensive, floor, fee):
    rate = fee / 10000.
    units = np.zeros(len(src.names))
    earmark = np.zeros_like(units)
    active = np.zeros(len(units), dtype=bool)
    cash = 10000.
    nav, daily, trades, blocks = [], [], [], []
    for i, day in enumerate(src.dates):
        p = src.prices[i]
        start = cash + units @ p
        nav.append(start)
        if i+1 == len(src.dates):
            break
        fees = 0.
        desired = defensive[i]
        available = src.observed[i]
        flags = np.where(available, desired, active)
        volume = units*p
        gross = np.zeros_like(units)
        if i in src.weights:
            base = src.weights[i]
            w = base * np.where(flags, floor, 1.)
            # Freeze any existing illiquid shares. A frozen order is revisited on an observed open.
            frozen = (~available) & (np.abs(w*start-volume)>1e-7)
            if np.any(frozen):
                raise ValueError(("untradeable U83 rebalance",day,src.names[frozen]))
            net = start - src.rebalance_fees[i]*start/src.nav[i]
            for _ in range(50):
                delta = w*net-volume
                trade = np.abs(delta) > start*TOL
                cost = trade.sum() + np.abs(delta[trade]).sum()*rate
                if abs(net-(start-cost))<1e-8:
                    break
                net = start-cost
            else:
                raise ArithmeticError(("unsettled costs",day))
            earmark = (base-w)*net
        else:
            change = flags!=active
            capital = volume+earmark
            trade = change & (capital > 1e-6)
            delta = np.zeros_like(units)
            # With a fee of one per ticket, target the post-cost slice of the sleeve.
            f = np.where(flags, floor, 1.)
            direction = np.sign(f*capital-volume)
            delta[trade] = ((f*(capital-1.)-volume)/(1.+f*rate*direction))[trade]
            trade &= np.abs(delta)>start*TOL
            if np.any(trade & (np.sign(delta)!=direction)):
                raise ArithmeticError(("uneconomic order",day))
            earmark[trade] -= delta[trade]+1.+np.abs(delta[trade])*rate
        for j in np.flatnonzero(trade):
            assert available[j],(day,src.names[j])
            value = delta[j]
            charge = 1.+abs(value)*rate
            units[j] += value/p[j]
            fees += charge
            cash -= value+charge
            trades.append((day,src.names[j],"open",value,p[j],charge))
        active = flags
        affected = np.flatnonzero((earmark>1e-6) & active)
        for j in affected:
            blocks.append((day,src.names[j],earmark[j]/start))
        for j, frac, stop_px in src.stops.get(i, []):
            earmark[j] *= (1.-frac)
            sold = units[j]*frac
            if sold*stop_px < 1e-7:
                continue
            value = sold*stop_px
            fee_stop = 1.+value*rate
            cash += value-fee_stop
            units[j] -= sold
            fees += fee_stop
            gross[j] += sold*(stop_px-p[j])
            trades.append((day,src.names[j],"stop",-value,stop_px,fee_stop))
        assert cash>=-1e-4 and cash+1e-4>=earmark.sum() and min(units*p)>=-1e-5,(day,cash,earmark.sum())
        gross += units*(src.prices[i+1]-p)
        next_nav = cash+units@src.prices[i+1]
        assert abs(start+gross.sum()-fees-next_nav)<1e-5
        a,b = gross/start,src.gross[i]/src.nav[i]
        d = a-b
        fees_diff = src.fees[i]/src.nav[i]-fees/start
        r,rb = next_nav/start-1.,src.nav[i+1]/src.nav[i]-1.
        link = (np.log1p(r)-np.log1p(rb))/(r-rb) if abs(r-rb)>1e-10 else 1./(1.+rb)
        avoided = d[(b<0)&(d>0)].sum()
        missed = d[(b>0)&(d<0)].sum()
        residual = d.sum()-avoided-missed
        daily.append((day,fees,len(affected),sum(earmark)/start,avoided*link,missed*link,residual*link,fees_diff*link))
    frame = pd.DataFrame(daily,columns=["date","fees","legs","reserved","avoided","missed","other_exposure","cost_effect"]).set_index("date")
    np.testing.assert_allclose(frame.iloc[:,-4:].sum().sum(),np.log(nav[-1]/src.nav[-1]),atol=1e-7)
    return pd.Series(nav,index=src.dates),frame,trades,blocks


def performance(s):
    peak = s.cummax()
    dd = s/peak-1
    trough = dd.idxmin()
    years = (s.index[-1]-s.index[0]).days/365.25
    return dict(cagr=(s.iloc[-1]/s.iloc[0])**(1/years)-1,maxdd=dd.min(),peak=s.loc[:trough].idxmax(),
                trough=trough,total=s.iloc[-1]/s.iloc[0]-1,final=s.iloc[-1])


def main(second=False,pair=False):
    families = rimbalzo.FAMILIES if second else FAMILIES
    recoveries = ("prezzo","tempo") if second else SAMPLE
    signal_fn = rimbalzo.signals if second else signals
    suffix = "_B" if second else ""
    if pair:
        families, recoveries, suffix = coppia.FAMILIES, SAMPLE, "_C"
    summary, yearly, attrib, audit, episodes = [], [], [], [], []
    for market, benchmark in MARKETS.items():
        close = pd.read_pickle(CACHE / f"{market}_C.pkl")
        account_rows, order_rows = [], []
        for fee in (15,30):
            src = source(market,fee)
            prefix = source(market,fee,"prefix")
            cache = {}
            def get(family, recovery, lag):
                key = family,recovery,lag
                if key not in cache:
                    dates = src.dates
                    if pair:
                        s = coppia.signals(close,market,*key)
                        short = coppia.signals(close.loc[:prefix.dates[-1]],market,*key,period="prefix")
                    else:
                        s = signal_fn(close,benchmark,*key)
                        short = signal_fn(close.loc[:prefix.dates[-1]],benchmark,*key)
                    pd.testing.assert_frame_equal(short,s.loc[short.index])
                    cache[key] = s.loc[dates].to_numpy()
                return cache[key]
            variants = [("U83",np.zeros_like(src.prices,dtype=bool),1.)]
            for f in families:
                for r in recoveries:
                    for rem in (.5,0.):
                        variants.append((f"{f}_{r}_{int(100*rem)}",get(f,r,1),rem))
                variants.append((f"{f}_{recoveries[0]}_50_lag2",get(f,recoveries[0],2),.5))
            for mode,state,floor in variants:
                curve,deals,orders,blocks = simulate(src,state,floor,fee)
                trunc,_,short_orders,_ = simulate(prefix,state[:len(prefix.dates)],floor,fee)
                err = np.max(np.abs(trunc-curve.loc[trunc.index]))
                assert err<.001 and short_orders==[o for o in orders if o[0]<prefix.dates[-1]],(mode,err)
                if mode=="U83":
                    assert np.max(np.abs(src.nav-curve))<.001
                audit.append((market,fee,mode,src.parity,err,len(short_orders),len(orders)))
                for window,start,end in (("intero",None,None),("2020-23",None,"2024-01-02"),("2024+", "2024-01-02",None),("lug26+","2026-07-01",None)):
                    s=curve.loc[start:end]
                    summary.append(dict(market=market,bps=fee,mode=mode,window=window,**performance(s)))
                for year in range(2020,2027):
                    ss=curve.loc[f"{year}-01-01":f"{year+1}-01-05"]
                    end=curve.loc[f"{year+1}-01-01":].head(1)
                    if len(end): ss=ss.loc[:end.index[0]]
                    yearly.append((market,fee,mode,year,ss.iloc[-1]/ss.iloc[0]-1))
                sums=deals[["avoided","missed","other_exposure","cost_effect"]].sum().to_dict()
                attrib.append(dict(market=market,bps=fee,mode=mode,days=(deals.legs>0).sum(),mean_cash_overlay=deals.reserved.mean(),fees=deals.fees.sum(),orders=len(orders),**sums))
                frame=deals.reindex(curve.index).assign(nav=curve,mode=mode,bps=fee)
                account_rows.append(frame)
                order_rows.extend((fee,mode,*row) for row in orders)
                if blocks:
                    b=pd.DataFrame(blocks,columns=["date","ticker","reserved"])
                    groups = deals.legs.gt(0)
                    for _,part in deals.loc[groups].groupby(groups.ne(groups.shift()).cumsum()[groups]):
                        start,end=part.index[0],part.index[-1]
                        after=curve.index[curve.index.get_loc(end)+1]
                        tickers="|".join(sorted(b.loc[b.date.between(start,end),"ticker"].unique()))
                        delta=part[["avoided","missed","other_exposure","cost_effect"]].sum().sum()
                        episodes.append((market,fee,mode,start,after,len(part),tickers,delta))
        raw=CACHE/"results";raw.mkdir(exist_ok=True)
        pd.concat(account_rows).to_csv(raw/f"NAV_{market}{suffix}.csv.gz",float_format="%.11g",compression={"method":"gzip","mtime":0})
        pd.DataFrame(order_rows,columns=["bps","mode","date","ticker","kind","notional","price","cost"]).to_csv(raw/f"ORDINI_{market}{suffix}.csv.gz",index=False,float_format="%.11g",compression={"method":"gzip","mtime":0})
        print(market,flush=True)
    for name,rows,cols in (("SINTESI",summary,None),("ANNI",yearly,"market bps mode year total"),
                           ("ATTRIBUZIONE",attrib,None),("AUDIT",audit,"market bps mode parent_error prefix_error prefix_orders orders"),
                           ("EPISODI",episodes,"market bps mode exit_open end_open days tickers log_difference")):
        pd.DataFrame(rows,columns=cols.split() if cols else None).to_csv(RESULTS/(name+suffix+".csv"),index=False,float_format="%.12g")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--second",action="store_true")
    parser.add_argument("--pair",action="store_true")
    args=parser.parse_args()
    main(args.second,args.pair)
