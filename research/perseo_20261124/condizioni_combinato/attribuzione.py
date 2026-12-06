"""Attribuzione riconciliata del conto e inferenza appaiata sulle regole congelate."""
import numpy as np
import pandas as pd

from replay_condizioni import OUT, PARENT, WORK, load_csv, save, state
from analisi_sfida import block_intervals
from episodi import rotations

MARKETS = ("USA","EU","TR")
NEW = ("FORZA63","ACCORDO")
PRIMARY = [("FORZA63","U109"),("ACCORDO","U109"),("FORZA63","COMBINATO"),
           ("ACCORDO","COMBINATO"),("FORZA63","DIREZIONE63")]


def read_pair(stem, market):
    return pd.concat([load_csv(PARENT / f"{stem}_momenti_{market}.csv.gz"),
                      load_csv(OUT / f"{stem}_condizioni_{market}.csv.gz")], ignore_index=True)


def log_attribution(nav, orders, mark):
    # Value positions at each opening before its orders. Charge actual execution versus
    # the opening, including intraday stop fills, and allocate the day's log return.
    days = nav.index
    names = pd.Index(sorted(orders.ticker.unique()))
    mark = mark.loc[days, names].to_numpy()
    o = orders[orders.date < days[-1]]
    i, j = days.get_indexer(o.date), names.get_indexer(o.ticker)
    assert min(i) >= 0 and min(j) >= 0
    shares = o.notional.to_numpy() / o.price.to_numpy()
    changes = np.zeros_like(mark)
    slippage = np.zeros_like(mark)
    fees = np.zeros(len(days))
    np.add.at(changes,(i,j),shares)
    np.add.at(slippage,(i,j),shares*(mark[i,j]-o.price.to_numpy()))
    np.add.at(fees,i,o.fee)
    next_move = changes.cumsum(axis=0)[:-1] * np.diff(mark, axis=0)
    pnl = np.column_stack((next_move+slippage[:-1],-fees[:-1]))
    err = np.abs(pnl.sum(axis=1)-np.diff(nav.to_numpy())).max()
    assert err < 2e-6, err
    r = np.diff(nav.to_numpy()) / nav.to_numpy()[:-1]
    scale = np.divide(np.log1p(r),r,out=np.ones_like(r),where=r!=0)
    detail = pd.DataFrame(pnl * (scale/nav.to_numpy()[:-1])[:,None],
                          index=days[:-1], columns=[*names,"COSTI"])
    assert np.isclose(detail.sum().sum(),np.log(nav.iloc[-1]/nav.iloc[0]),atol=2e-10)
    return detail,err


def monthly_returns(curves, clock):
    frame = curves.reindex(clock)
    assert frame.notna().all().all() and len(frame)==83
    growth = np.diff(np.log(frame.to_numpy()),axis=0)
    rows = pd.DataFrame(growth,columns=frame.columns,index=clock[:-1])
    rows.index.name = "date"
    return rows.reset_index().assign(end=clock[1:])


def run():
    intervals, cagr, periods, ticker_groups, link, ledgers = {}, [], [], [], [], []
    monthly, plans, effects, comparisons, checks = [], [], [], [], []
    for m in MARKETS:
        signals = load_csv(OUT/f"segnali_condizioni_{m}.csv")
        parent_signals = load_csv(PARENT/f"segnali_momenti_{m}.csv")
        fields = ["date","known","old","DIREZIONE","COMBINATO"]
        pd.testing.assert_frame_equal(signals[fields], parent_signals[fields])
        s = signals.set_index("date")
        parent = state(m,"full")
        clock = rotations("selezione_regionale.csv",m).index
        navs, orders = read_pair("nav",m), read_pair("ordini",m)
        metrics = read_pair("conti",m)
        cagr.append(metrics)
        with np.load(WORK/"corrette"/f"{m}.npz") as f:
            dates = pd.DatetimeIndex(f["dates"])
            raw = pd.DataFrame(f["open"],index=dates,columns=f["names"])
            close = pd.DataFrame(f["close"],index=dates,columns=f["names"])
        mark = raw.fillna(close.ffill().shift()).fillna(1.)
        assert set(s.index).issubset(parent.plans.index)
        for (fee,lag), part in navs.groupby(["bps","lag"]):
            curves = part.pivot(index="date", columns="method", values="nav")
            rr = monthly_returns(curves,clock)
            for k,sub in [("intero",rr),("pre2024",rr[rr.date.dt.year<2024]),
                          ("dal2024",rr[rr.date.dt.year>=2024]),("senza2025",rr[rr.date.dt.year!=2025])]:
                yrs = (sub.end-sub.date).dt.days.sum()/365.2425
                ann = np.expm1(sub[curves.columns].sum()/yrs)
                for rule,x in ann.items():
                    periods.append(dict(market=m,bps=fee,lag=lag,period=k,method=rule,cagr=x,
                                        delta_u109=x-ann.U109,n=len(sub)))
            monthly.append(rr.assign(market=m,bps=fee,lag=lag))
            if fee != 15 or lag: continue
            for rule,ref in PRIMARY:
                intervals[m,rule,ref] = rr[["date"]].assign(delta=rr[rule]-rr[ref])
            delta = rr.COMBINATO-rr.U109
            for n in (0,1,3):
                kept = rr.drop(delta.nlargest(n).index)
                yrs = (kept.end-kept.date).dt.days.sum()/365.2425
                a,b = np.expm1(kept[["COMBINATO","U109"]].sum()/yrs)
                checks.append(dict(market=m,omitted=n,cagr_comb=a,cagr_u109=b,diff=a-b,
                                   omitted_months="|".join(rr.loc[delta.nlargest(n).index,"date"].dt.strftime("%Y-%m"))))
            for t, d in rr.assign(dlog=delta).iterrows():
                link.append(dict(market=m,date=d.date,end=d.end,log_difference=d.dlog))
            att = {}
            for rule in ("U109","DIREZIONE","COMBINATO"):
                o = orders[(orders.bps==fee)&(orders.lag==lag)&(orders.method==rule)]
                att[rule],e = log_attribution(curves[rule],o,mark)
                ledgers.append(dict(market=m,method=rule,max_daily_pnl_error=e))
            for ref in ("U109","DIREZIONE"):
                contrib = att["COMBINATO"].subtract(att[ref], fill_value=0)
                for t,x in contrib.sum().items():
                    ticker_groups.append(dict(market=m,ref=ref,ticker=t,log_difference=x))
                exact = contrib.sum(axis=1)
                np.testing.assert_allclose(exact.sum(),np.log(curves.COMBINATO.iloc[-1]/curves[ref].iloc[-1]),
                                           atol=2e-10)
            boundaries = parent.plans.index.intersection(curves.index).union(curves.index[[0,-1]]).sort_values()
            for date,end in zip(boundaries,boundaries[1:]):
                has = date in s.index
                curr = s.loc[date] if has else None
                old = curr.old if has else None
                c = curr.COMBINATO if has else None
                d = curr.DIREZIONE if has else None
                if has and c != old:
                    status = "accordo" if d == c else ("solo_combinato" if d == old else "diversi")
                else:
                    status = "solo_direzione" if has and d!=old else ("nessun_cambio" if has else "senza_segnale")
                returns = np.log(curves.loc[end]/curves.loc[date])
                gross = np.nan
                if has and c!=old:
                    px = raw.loc[[date,end],[c,old]].to_numpy()
                    if (np.isfinite(px)&(px>0)).all():
                        simple = px[1]/px[0]-1.
                        gross = simple[0]-simple[1]
                row = dict(market=m,date=date,end=end,old=old,COMBINATO=c,DIREZIONE=d,regime=status,
                           has_signal=has,changed=has and c!=old,gross_spread=gross,
                           forza63_accept=has and curr.FORZA63!=old,
                           acc_accept=has and curr.ACCORDO!=old,
                           net_log=returns.COMBINATO-returns.U109,
                           versus_direzione=returns.COMBINATO-returns.DIREZIONE)
                plans.append(row)
            mp = pd.DataFrame([x for x in plans if x["market"]==m])
            np.testing.assert_allclose(mp.net_log.sum(),delta.sum(),atol=1e-12)
            for reg,g in mp.groupby("regime"):
                effects.append(dict(market=m,regime=reg,n=len(g),gross_n=g.gross_spread.count(),
                                    gross_wins=(g.gross_spread>0).sum(),mean_gross=g.gross_spread.mean(),
                                    log_sum=g.net_log.sum(),log_vs_dir=g.versus_direzione.sum()))
            for rule in ["COMBINATO","FORZA63","ACCORDO"]:
                g = mp[mp[{"COMBINATO":"changed","FORZA63":"forza63_accept","ACCORDO":"acc_accept"}[rule]]]
                observed=g.gross_spread.dropna()
                comparisons.append(dict(market=m,method=rule,switches=len(g),observed=len(observed),
                                        wins=(observed>0).sum(),avg_gross=observed.mean(),
                                        avg_win=observed[observed>0].mean(),avg_loss=observed[observed<0].mean()))
    ci=block_intervals(intervals,["market","method","reference"])
    assert len(ci)==15
    files=[("intervalli_15",ci),("scenari",pd.concat(cagr)),("periodi",pd.DataFrame(periods)),
           ("attribuzione_etf",pd.DataFrame(ticker_groups)),("mesi",pd.DataFrame(link)),
           ("concentrazione",pd.DataFrame(checks)),("piani",pd.DataFrame(plans)),
           ("attribuzione_scelte",pd.DataFrame(effects)),("cambi",pd.DataFrame(comparisons)),
           ("riconciliazione",pd.DataFrame(ledgers)),("mensili",pd.concat(monthly))]
    for file,frame in files:
        save(frame,OUT/(file+".csv"))


if __name__=="__main__":
    run()
