"""U62. Run from the U60 price workspace. See README.md for input paths."""
import argparse
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "u60"))
from ranking60 import prices

MARKETS = {"USA":"SPY", "EU":"SXR8.DE", "TR":"IE00B5BMR087"}
CUTOFF = pd.Timestamp("2026-07-01")


def make_plans(top):
    plans = []
    previous = ()
    for date, group in top.groupby("date", sort=True):
        g = group.sort_values("rank")
        assert g["rank"].tolist() == list(range(1, 11)) and g.ticker.is_unique
        assert g.known.max() < date and g.end.nunique() == 1
        names = tuple(g.ticker)
        chosen = [ticker for ticker in previous if ticker in names[:4]]
        for ticker in names:
            if len(chosen) == 2:
                break
            if ticker not in chosen:
                chosen.append(ticker)
        previous = tuple(sorted(chosen, key=names.index))
        plans.append((date, g.end.iloc[0], names, previous))
    return plans


def log_basket(values):
    return np.log(np.mean(values)) if len(values) and np.isfinite(values).all() else np.nan


def price_diagnostics(market, dates, names, op, plans, archive):
    ids = pd.Index(names)
    masks = {}
    for year in sorted({p[0].year for p in plans}):
        with np.load(ROOT / f"u61/results/SCORE_{market}_{year}.npz") as z:
            np.testing.assert_array_equal(z["names"], names)
            masks.update(zip(pd.to_datetime(z["dates"]), np.isfinite(z["residual"]), strict=True))
    out = []
    for date, end, top, selected in plans:
        for lag in (0, 1):
            i, j = dates.get_indexer([date, end])
            assert min(i,j) >= 0
            growth = op[j+lag] / op[i+lag]
            row = dict(market=market,date=date,end=end,period="STORIA" if date<CUTOFF else "ESTENSIONE",
                       lag=lag, native_a=top[0],native_b=top[1], u62_a=selected[0],u62_b=selected[1],
                       changed=set(top[:2])!=set(selected))
            ref = archive.loc[(market,date,lag)]
            for label, tickers in (("native",top[:2]),("u62",selected)):
                pos = ids.get_indexer(tickers)
                assert min(pos)>=0
                a,b = growth[pos]
                row.update({label+"_A":np.log(a), label+"_B":np.log(b),label+"_PAIR":log_basket([a,b])})
            np.testing.assert_allclose([row["native_"+role] for role in ("A","B","PAIR")],
                                       ref[["NATIVO_A","NATIVO_B","NATIVO_PAIR"]].astype(float),atol=2e-12,equal_nan=True)
            tail = growth[ids.get_indexer(top[2:])]
            mask = masks[date]
            visible = mask & np.isfinite(growth)
            row.update(tail=log_basket(tail), eligible=int(mask.sum()),observed=int(visible.sum()),
                       basket=log_basket(growth[visible]), native_ic=ref.ic_native,
                       benchmark=np.log(growth[ids.get_loc(MARKETS[market])]),
                       u44_pair=ref.U44_TITOLARI_PAIR)
            for role in ("A","B","PAIR"):
                row["delta_"+role]=row["u62_"+role]-row["native_"+role]
            row["native_minus_tail"]=row["native_PAIR"]-row["tail"]
            row["native_minus_basket"]=row["native_PAIR"]-row["basket"]
            row["native_minus_benchmark"]=row["native_PAIR"]-row["benchmark"]
            row["native_A_minus_B"]=row["native_A"]-row["native_B"]
            row["u44_minus_native"]=row["u44_pair"]-row["native_PAIR"]
            out.append(row)
    return out


def post_fee_weights(values, targets, wealth, bps):
    """Solve invested wealth plus proportional fees and nonzero fixed tickets = initial NAV."""
    rate = bps/10000
    fixed = float(bps > 0)
    goal = 0.5 * targets.astype(float)
    invested = wealth
    for _ in range(100):
        orders = invested*goal-values
        active = np.abs(orders)>1e-8
        fees = float(active.sum())*fixed + rate*np.abs(orders[active]).sum()
        adjusted = wealth-fees
        if abs(adjusted-invested)<1e-10:
            assert adjusted>0
            return goal*adjusted, fees, int(active.sum()), np.abs(orders[active]).sum()
        invested=adjusted
    raise ValueError("La soluzione per costi e controvalori non converge")


def shadow(market, dates, names, opens, plans, policy, bps, lag):
    idx=pd.Index(names)
    decisions={dates.get_loc(d)+lag:(d,idx.get_indexer(top[:2] if policy=="NATIVO" else pair))
               for d,_,top,pair in plans}
    start=min(decisions)
    stop=dates.get_loc(plans[-1][1])+lag
    held=np.zeros(len(names))
    cash=10000.
    last=np.full(len(names),np.nan)
    daily=[]
    target=None
    decision_idx=None
    for t in range(start,stop+1):
        fresh=np.isfinite(opens[t]) & (opens[t]>0)
        last[fresh]=opens[t,fresh]
        pos=np.flatnonzero(held)
        assert np.isfinite(last[pos]).all()
        wealth=cash + held[pos] @ last[pos]
        fee=notional=0.
        orders=0
        delay=np.nan
        skipped=int(t in decisions and target is not None)
        if t in decisions:
            decision_idx=t
            _,target=decisions[t]
            assert len(set(target))==2 and min(target)>=0
        stale=int((~fresh[pos]).sum())
        if t<stop and target is not None:
            active=np.union1d(pos,target)
            if fresh[active].all():
                px=opens[t,active]
                values=held[active]*px
                dest,fee,orders,notional=post_fee_weights(values,np.isin(active,target),wealth,bps)
                cash=wealth-fee-dest.sum()
                assert abs(cash)<1e-7
                held[active]=dest/px
                delay=t-decision_idx
                target=None
        if t==stop and target is not None:
            skipped=1
        equity=cash+held[np.flatnonzero(held)]@last[np.flatnonzero(held)]
        assert abs(wealth-fee-equity)<1e-7
        # Opening NAV before today's decision permits partitioning returns and commissions at the cutoff.
        daily.append(dict(market=market,policy=policy,bps=bps,lag=lag,date=dates[t],pre=wealth,
                          post=equity,fees=fee,orders=orders,turnover=notional/wealth,
                          delay=delay,skipped=skipped,stale=stale))
    return pd.DataFrame(daily)


def drawdown(nav):
    return float(np.min(nav/np.maximum.accumulate(nav)-1))


def summarize_shadow(frame, boundary):
    records=[]
    for period,selection in [("STORIA",(frame.date<=boundary)),("ESTENSIONE",frame.date>=boundary)]:
        f=frame.loc[selection]
        # Include both pre- and post-order marks. The final date belongs to the next interval.
        events=f.iloc[:-1]
        path=np.r_[events[["pre","post"]].to_numpy().ravel(), f.pre.iloc[-1]]
        net=path[-1]/path[0]-1
        years=(f.date.iloc[-1]-f.date.iloc[0]).days/365.25
        records.append(dict(**frame.iloc[0][["market","policy","bps","lag"]].to_dict(),period=period,
                            begin=f.date.iloc[0],end=f.date.iloc[-1],ret=net,cagr=(1+net)**(1/years)-1 if period=="STORIA" else np.nan,
                            maxdd=drawdown(path), orders=events.orders.sum(),fees=events.fees.sum(),
                            turnover=events.turnover.sum(),rebalances=events.delay.count(),
                            delayed=(events.delay>0).sum(),max_delay=events.delay.max(),
                            stale_days=(events.stale>0).sum(),
                            skipped=f.skipped.iloc[1:].sum()))
    return records


def summarize_predictions(months):
    rows=[]
    metrics=["native_minus_basket","native_minus_tail","native_A_minus_B","native_minus_benchmark",
             "u44_minus_native","native_ic","delta_A","delta_B","delta_PAIR"]
    for (market,period,lag),g in months.groupby(["market","period","lag"]):
        # Sample contiguous calendar blocks, keeping missing months in chronological position.
        rng=np.random.default_rng(6201)
        length=len(g)
        starts=rng.integers(0,length,size=(5000,int(np.ceil(length/6))))
        blocks=((starts[:,:,None]+np.arange(6))%length).reshape(5000,-1)[:,:length]
        for metric in metrics:
            v=g[metric].to_numpy()
            obs=v[np.isfinite(v)]
            if not len(obs):
                continue
            ci=[np.nan,np.nan]
            if period=="STORIA":
                samp=v[blocks]
                means=np.nansum(samp,axis=1)/np.maximum(1,np.isfinite(samp).sum(axis=1))
                ci=np.quantile(means[np.isfinite(samp).any(axis=1)],[.025,.975])
            switched=g.loc[g.changed,metric].dropna()
            rows.append(dict(market=market,period=period,lag=lag,metric=metric,n=len(obs),mean=obs.mean(),
                             median=np.median(obs),positive=(obs>0).sum(),zero=(obs==0).sum(),ci_low=ci[0],ci_high=ci[1],
                             omit_best3=np.sort(obs)[:-3].mean() if len(obs)>3 and period=="STORIA" else np.nan,
                             changed_n=len(switched),changed_mean=switched.mean(),
                             changed_wins=(switched>0).sum()))
    return pd.DataFrame(rows)



def forward_accounts(market, dates, names, opens, daily, inputs):
    if market=="USA":
        archive, = inputs.rglob("PERSEO_U44_VETO_ECONOMICO_USA_20261128.zip")
        with ZipFile(archive) as z:
            source=pd.read_csv(z.open("u44_veto/results/NAV.csv"),parse_dates=["date"])
        f=source.query("cost==15 and phase=='POST_LUGLIO' and model=='RICCO'")
    else:
        version="u56" if market=="EU" else "u59"
        source=pd.read_csv(ROOT/version/"results/NAV.csv",parse_dates=["date"])
        f=source.query("bps==15 and lag==0 and rule=='U44'")
    full=f.set_index("date").nav.sort_index()
    observed=pd.Series(opens[:,pd.Index(names).get_loc(MARKETS[market])],index=dates)
    account=daily.set_index("date").pre
    cuts=list(pd.to_datetime(["2026-07-01","2026-08-03","2026-09-01","2026-10-01","2026-11-02"]))
    out=[]
    for period,begin,end in [("COMUNE",cuts[0],cuts[-1]),("ULTIMO_U44",cuts[0],full.index[-1]),
                             *(("CICLO",a,b) for a,b in zip(cuts[:-1],cuts[1:]))]:
        for label,series in (("U44",full),("NATIVO_OMBRA",account),("BENCHMARK",observed)):
            if begin not in series.index or end not in series.index:
                continue
            sub=series.loc[begin:end]
            assert np.isfinite(sub.iloc[[0,-1]]).all()
            out.append(dict(market=market,period=period,series=label,begin=begin,end=end,
                            ret=sub.iloc[-1]/sub.iloc[0]-1,maxdd=drawdown(sub.ffill().to_numpy())))
    return out



def replication_attribution(market, dates, names, op, plans, forward):
    """European target membership, shown before portfolio weights on four completed cycles."""
    if market=="USA":
        return []
    if market=="EU":
        archive=pd.read_csv(ROOT/"u56/results/COPERTURA_RANKING_U44.csv",parse_dates=["date"])
        targets={r.date:[r.first,r.second] for r in archive.itertuples()}
    else:
        archive=pd.read_csv(ROOT/"u59/results/COPERTURA_U51.csv",parse_dates=["date"])
        targets={r.date:r.targets_u44.split("|") for r in archive.itertuples()}
    full={r["begin"]:r["ret"] for r in forward if r["market"]==market and r["period"]=="CICLO" and r["series"]=="U44"}
    rows=[]
    ids=pd.Index(names)
    for begin,end,top,_ in plans:
        if begin<CUTOFF:
            continue
        plan=targets[begin]
        loc=ids.get_indexer(plan)
        assert min(loc)>=0 and len(set(plan))==len(plan)
        growth=op[dates.get_loc(end)]/op[dates.get_loc(begin)]
        chosen=log_basket(growth[loc])
        native=log_basket(growth[ids.get_indexer(top[:2])])
        actual=np.log1p(full[begin])
        assert np.isfinite([chosen,native,actual]).all()
        rows.append(dict(market=market,date=begin,end=end,target="|".join(plan),members=len(plan),
                         native="|".join(top[:2]),native_log=native,target_log=chosen,u44_log=actual,
                         membership=chosen-native,portfolio=actual-chosen,total=actual-native))
    return rows


def common_dates(months):
    records=[]
    # Calendar-matched diagnostics. EU/TR can have different first exchange sessions.
    copy=months.assign(month=months.date.dt.to_period("M").astype(str))
    for (period,lag),g in copy.groupby(["period","lag"]):
        for metric in ("native_minus_tail","native_minus_basket","native_A_minus_B","delta_PAIR","u44_minus_native"):
            panel=g.pivot(index="month",columns="market",values=metric).dropna()
            for market in panel:
                vals=panel[market]
                records.append(dict(period=period,lag=lag,metric=metric,market=market,n=len(vals),
                                    mean=vals.mean(),positive=(vals>0).sum()))
    return pd.DataFrame(records)



def historical_choices(monthly):
    picks=pd.read_csv(ROOT/"u61/results/SCELTE.csv.gz",parse_dates=["date"])
    wide=picks.query("method=='U44_TITOLARI'").pivot(index=["market","date"],columns="role",values="ticker")
    q=monthly.query("period=='STORIA' and lag==0").merge(wide,on=["market","date"],how="left")
    records=[]
    for market,g in q.groupby("market"):
        sub=g[g.u44_minus_native.notna()].copy()
        sub["same"]=((sub.A==sub.native_a)&(sub.B==sub.native_b))|((sub.A==sub.native_b)&(sub.B==sub.native_a))
        for same,group in sub.groupby("same"):
            d=group.u44_minus_native
            records.append(dict(market=market,same_pair=same,n=len(group),mean=d.mean(),
                                wins=(d>1e-12).sum(),losses=(d< -1e-12).sum(),
                                omit_best3=d.sort_values().iloc[:-3].mean()))
    return pd.DataFrame(records)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--inputs",type=Path,required=True)
    parser.add_argument("--cache",type=Path,default=Path("cache_tr"))
    parser.add_argument("--out",type=Path,default=HERE/"results")
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    top=pd.read_csv(ROOT/"u60/results/TOP10.csv",parse_dates=["date","end","known"])
    archived=pd.read_csv(ROOT/"u61/results/MESI.csv",parse_dates=["date"]).set_index(["market","date","lag"])
    observations=[]; shadow_stats=[]; all_daily=[]; layers=[]; bench=[]; checks=[]; forward=[]; replication=[]
    for market,benchmark in MARKETS.items():
        d,n,op,_=prices(market,args.inputs,args.cache)
        source=top[top.market.eq(market)]
        plans=make_plans(source)
        assert len(plans)==82
        for k in range(1,len(plans)+1):
            assert make_plans(source[source.date<=plans[k-1][0]])==plans[:k]
        observations.extend(price_diagnostics(market,d,n,op,plans,archived))
        for lag in (0,1):
            for bps in (0,15,30):
                for model in ("NATIVO","U62"):
                    daily=shadow(market,d,n,op,plans,model,bps,lag)
                    shadow_stats.extend(summarize_shadow(daily,d[d.get_loc(CUTOFF)+lag]))
                    all_daily.append(daily)
                    if model=="NATIVO" and bps==15 and lag==0:
                        forward.extend(forward_accounts(market,d,n,op,daily,args.inputs))
        replication.extend(replication_attribution(market,d,n,op,plans,forward))
        counts=pd.read_csv(ROOT/f"u60/results/CONTI_{market}.csv.gz")
        layers.append(counts[counts.role.eq("U44")])
        nav=pd.read_csv(ROOT/f"u60/results/NAV_{market}.csv.gz",parse_dates=["date"])
        account=nav.query("role=='U44' and layer=='U44_COMPLETO' and bps==15 and lag==0").set_index("date").nav
        bm=pd.Series(op[:,pd.Index(n).get_loc(benchmark)],index=d).reindex(account.index)
        omitted=int(bm.isna().sum())
        assert np.isfinite(bm.iloc[[0,-1]]).all()
        bm=bm.ffill()
        dates=[account.index[0], *[account[account.index.year==y].index[-1] for y in range(2020,2027)]]
        for begin,end in [(dates[0],dates[-1]),*zip(dates[:-1],dates[1:])]:
            for label,val in (("U44",account),(benchmark,bm)):
                s=val.loc[begin:end]
                years=(end-begin).days/365.25
                whole=begin==dates[0] and end==dates[-1]
                bench.append(dict(market=market,series=label,period="STORIA" if whole else "ANNO",begin=begin,end=end,ret=s.iloc[-1]/s.iloc[0]-1,
                                  cagr=(s.iloc[-1]/s.iloc[0])**(1/years)-1 if whole else np.nan,
                                  maxdd=drawdown(s.to_numpy()),benchmark_missing=omitted if whole else np.nan))
        checks.append(dict(market=market,prefixes=len(plans),reproduced_native_pairs=2*len(plans),
                           holdings_executable_and_budgets_verified=12,benchmark=benchmark))
    monthly=pd.DataFrame(observations)
    summary=summarize_predictions(monthly)
    for fname,df in [("MESI",monthly),("SINTESI_RANKING",summary),("CONTI_OMBRA",pd.DataFrame(shadow_stats)),
                     ("LIVELLI_U44",pd.concat(layers)),("U44_E_BENCHMARK",pd.DataFrame(bench)),("CONFRONTO_LUGLIO",pd.DataFrame(forward)),
                     ("MESI_COMUNI",common_dates(monthly)),("ATTRIBUZIONE_REPLICA",pd.DataFrame(replication)),
                     ("TITOLARI_STORICI",historical_choices(monthly))]:
        df.to_csv(args.out/(fname+".csv"),index=False,float_format="%.10g")
    pd.concat(all_daily).to_csv(args.out/"NAV_OMBRA.csv.gz",index=False,float_format="%.10g",
                                compression={"method":"gzip","mtime":0})
    (args.out/"QA.json").write_text(json.dumps(checks,indent=2)+"\n")


if __name__=="__main__":
    main()
