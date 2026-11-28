"""Cross-basket verification of the archived U44 policy on U38 tapes."""

from dataclasses import dataclass
from pathlib import Path
import json
import sys
import warnings

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score


ROOT = Path("review_src").resolve()
OUT = Path(__file__).resolve().parent / "results"
sys.path.insert(0,str(ROOT/"u44_veto"))

from veto import (CASES, ECON, HARM_LEVEL, RICH, SCORE, START, WARMUP, Collector,
                  DecisionInputs, Estimate, LiveVeto, Predictor, account, branch, build_engine,
                  reentry)
from run42 import import_sources, new_context
from run44 import metrics, rank3, retain, switch_for_date


GEO = ("USA","EU","TR")
BASES = ("U38","RETAIN05","RANK3")
MODELS = ("ECON_LOCALE","VETO_LOCALE","VETO_CONDIVISO","VETO_ALTRI_PANIERI")


@dataclass
class Market:
    name: str
    ctx: tuple
    inputs: DecisionInputs
    scores: dict
    items: dict
    truth: pd.DataFrame
    coverage: list

    @property
    def days(self):
        return self.ctx[1]


def score_table(market,ctx,local,legal_tr):
    from forward import unique

    q,days,*_ = ctx
    marks = np.flatnonzero(q["events"])
    names = list(q["tickers"])
    if market=="USA":
        path = unique(ROOT/"OLC99_Economic_Top10_20261112","USA_SCORES.csv.gz")
        records = pd.read_csv(path,usecols=["signal_date","ticker",SCORE],parse_dates=["signal_date"])
        records = records.rename(columns={SCORE:"score"})
    else:
        records = local[local.market==market]
    grouped = {day:g for day,g in records.groupby("signal_date",sort=True)}
    available = pd.DatetimeIndex(sorted(grouped))
    permitted = set(names) if market!="TR" else legal_tr
    result = {}
    coverage = []
    for k in marks:
        date = days[k]
        j = available.searchsorted(date,side="left")-1
        first,second = (int(q[key][0,k]) for key in ("d1","d2"))
        rec = dict(market=market,date=date,first=names[first],second=names[second],
                   signal=pd.NaT,score_usable=False,reason="NO_PRIOR_RANKING",n_challengers=0)
        if j<0 or (date-available[j]).days>7:
            coverage.append(rec)
            continue
        signal = available[j]
        gr = grouped[signal]
        values = gr.set_index("ticker").score.reindex(names).to_numpy()
        have = np.array([n in permitted and "CASH_" not in n for n in names]) & np.isfinite(values)
        ranking = np.argsort(-np.where(have,values,-np.inf),kind="stable")
        ranking = ranking[have[ranking]][:10]
        rivals = [int(x) for x in ranking if x not in (first,second)][:8]
        rec.update(signal=signal,n_challengers=len(rivals))
        if market=="USA":
            assert list(ranking[:2])==[first,second],date
        if first==second:
            rec["reason"] = "SAME_TICKER"
        elif not np.isfinite(values[[first,second]]).all():
            rec["reason"] = "MISSING_SCORE_U38"
        elif len(rivals)!=8:
            rec["reason"] = "SHORT_LIST"
        else:
            result[k] = signal,values,np.array([first,second,*rivals])
            rec.update(score_usable=True,reason="SCORED")
        coverage.append(rec)
    if market=="USA":
        assert len(result)==len(marks)
    return result,coverage,marks


def prepare_market(market,ctx,scored,coverage,marks,previous,replay,engine):
    inputs = DecisionInputs(ctx[0],scored,ctx[-1])
    logger = Collector(inputs)
    _,book,_,bank = account(previous,replay,engine,market,ctx,CASES[0],logger,True)
    nav = book["ledger"][:,0]
    dates = ctx[1]
    rows = []
    endings = dict(zip(marks,np.r_[marks[1:],len(dates)-1]))
    for k,item in logger.items.items():
        event = item[0]
        end = endings[k]
        assert end-k>=5
        control = branch(engine,bank,item,None,end)
        np.testing.assert_array_equal(control,nav[k:end+1])
        control_dd = float((control/np.maximum.accumulate(control)-1).min())
        for option in event.options:
            candidate = branch(engine,bank,item,option,end)
            assert candidate[0]==control[0] and (candidate>0).all()
            edge5,edge = np.log(candidate[[5,-1]]/control[[5,-1]])
            diff = float((candidate/np.maximum.accumulate(candidate)-1).min())-control_dd
            rows.append(dict(market=market,day=k,date=dates[k],maturity=dates[end],action=option.name,
                ticker=inputs.names[option.index],destination=option.index,rank=option.rank,
                u=.4*edge5+.6*edge+.25*diff,edge5=edge5,edge_cycle=edge,delta_dd=diff,
                native=option.native,rich=option.rich,is_partial=end==len(dates)-1 and end not in marks))
    for row in coverage:
        row["sampled"] = dates.get_loc(row["date"]) in logger.items
    print(market, "graduatorie",len(scored),"stati",len(logger.items),"rami",len(rows),flush=True)
    return Market(market,ctx,inputs,scored,logger.items,pd.DataFrame(rows),coverage)


class PanelPredictor(Predictor):
    """U44 fits with equal weight per calendar month across source baskets."""

    def __init__(self,markets):
        frames = []
        combined = {}
        self.sources = "+".join(m.name for m in markets)
        for ix,m in enumerate(markets):
            off = 10_000*ix
            prepared = m.truth.assign(day=m.truth.day+off,month=m.truth.date.dt.to_period("M"))
            frames.append(prepared)
            combined.update({k+off:v for k,v in m.items.items()})
        super().__init__(combined,pd.concat(frames,ignore_index=True))

    def _fit(self,cutoff,family):
        eligible = self.truth[(self.truth.maturity<cutoff)&~self.truth.is_partial]
        kernels = {}
        for name,g in eligible.groupby("action",sort=True):
            n = g.month.nunique()
            if n<WARMUP:
                continue
            rows = g.groupby("day").day.transform("size").to_numpy()
            month = g.groupby("month").day.transform("nunique").to_numpy()
            w = 1./(rows*month)
            assert abs(w.sum()-n)<1e-11
            x = np.stack(g[family].to_list())
            kernels[name] = Estimate(x,g.u.to_numpy(),w,False),Estimate(x,g.edge_cycle.to_numpy()<HARM_LEVEL,w,True)
            self.audits.append(dict(cutoff=cutoff,family=family,task=name,n=n,last_maturity=g.maturity.max()))
        good = self.weak[self.weak.maturity<cutoff].copy()
        months = self.truth.drop_duplicates("day").set_index("day").month
        good["month"] = months.reindex(good.index)
        n = good.month.nunique()
        gate = None
        if n>=WARMUP:
            x = np.stack([getattr(self.items[k][0],family) for k in good.index])
            w = 1/good.groupby("month").month.transform("size").to_numpy()
            assert abs(w.sum()-n)<1e-11
            gate = Estimate(x,good.weak.to_numpy(),w,True)
            self.audits.append(dict(cutoff=cutoff,family=family,task="WEAK",n=n,last_maturity=good.maturity.max()))
        return kernels,gate


def choose_functions(models):
    return {"U38":None,"RETAIN05":retain,"RANK3":rank3,**{
        name:(lambda event,stamp,m=fit,t=key:m.choose(event,stamp,t)[0]) for name,(fit,key) in models.items()}}


def known_gate(predictor,stamp):
    estimates,alarm = predictor.fit(stamp,RICH)
    return alarm is not None and "SWAP" in estimates


def grade_matched(m,modes,start,localfit):
    matched = []
    detection = []
    forecasts = []
    truth = m.truth.set_index(["day","action","destination"])
    pairs = m.truth.groupby("day",sort=True)
    for k,item in m.items.items():
        date = m.days[k]
        if date<start:
            continue
        event = item[0]
        option_set = [None,*event.options]
        optimal = max(option_set,key=lambda j:0. if j is None else truth.at[(k,j.name,j.index),"u"])
        offered = {"U38":None,"RANK3":rank3(event,date),"RETAIN05":retain(event,date),"ORACLE":optimal}
        for name,(fit,rule) in modes.items():
            op,weak,scores = fit.choose(event,date,rule)
            offered[name] = op
            if rule!=ECON and k in localfit.weak.index and np.isfinite(weak):
                matured = fit.weak[fit.weak.maturity<date]
                prior = matured.weak.mean()
                detection.append(dict(market=m.name,date=date,model=name,probability=weak,baseline_rate=prior,
                                      realized=bool(localfit.weak.at[k,"weak"])))
            for rival,u,harm in scores:
                r = truth.loc[(k,rival.name,rival.index)]
                forecasts.append(dict(market=m.name,date=date,model=name,action=rival.name,ticker=r.ticker,
                                      p_weak=weak,p_harm=harm,expected_utility=u,chosen=rival is op,
                                      realized_utility=r.u,realized_edge=r.edge_cycle))
        for name,op in offered.items():
            r = None if op is None else truth.loc[(k,op.name,op.index)]
            matched.append(dict(market=m.name,date=date,model=name,action="KEEP" if op is None else op.name,
                ticker="" if r is None else r.ticker,edge=0. if r is None else r.edge_cycle,
                u=0. if r is None else r.u,eligible=len(pairs.get_group(k))))
    return matched,detection,forecasts


def grade_scores(raw,classification):
    cols = ("market","model")
    account = []
    for keys,g in pd.DataFrame(raw).groupby(list(cols)):
        active = g[g.action!="KEEP"]
        losses = active[active.edge<0.]
        account.append(dict(zip(cols,keys),n=len(g),mean_utility=g.u.mean(),mean_edge=g.edge.mean(),
            swaps=int(active.action.eq("SWAP").sum()),retains=int(active.action.eq("RETAIN").sum()),false=len(losses),
            severe=int(losses.edge.lt(HARM_LEVEL).sum()),sum_false=losses.edge.sum()))
    evaluate = []
    for keys,g in pd.DataFrame(classification).groupby(list(cols)):
        y = g.realized.astype(int)
        evaluate.append(dict(zip(cols,keys),n=len(g),weak=int(y.sum()),signals=int((g.probability>=.55).sum()),
            brier=np.mean((g.probability-y)**2),brier_prior=np.mean((g.baseline_rate-y)**2),
            auc=roc_auc_score(y,g.probability) if y.nunique()>1 else np.nan))
    return account,evaluate


def trials(m,start,modes,previous,replay,engine,reference_scores,reference_daily,best_swap):
    from collections import defaultdict

    dates = m.days
    begin = dates.searchsorted(start,side="left")
    quote = lambda k:begin<=k<len(dates)-1
    outputs = defaultdict(list)
    run_dates = dates[begin:]
    frozen = {}
    choices = choose_functions(modes)

    def summary_line(name,case,curve,bench,actions,audit):
        stat = metrics(curve,run_dates,"STORICO")
        control = metrics(bench,run_dates,"STORICO")
        return dict(market=m.name,model=name,cost=case[0],lag=case[1],slip=case[2],confirm=case[3],
            begin=run_dates[0],end=run_dates[-1],**stat,base_cagr=control["cagr"],base_dd=control["maxdd"],
            delta_cagr=stat["cagr"]-control["cagr"],delta_dd=stat["maxdd"]-control["maxdd"],
            swaps=sum(e["action"]=="SWAP" for e in actions),retains=sum(e["action"]=="RETAIN" for e in actions),
            unit_error=audit[0],cash_error=audit[1])

    for case in CASES:
        row,book,base_audit,_ = account(previous,replay,engine,m.name,m.ctx,case)
        base = book["ledger"][:,0].copy()
        bps,lag,slip,confirm = case
        ref = reference_scores.query('market==@m.name and rule=="U38_STATIC" and window=="FULL" and bps==@bps and lag==@lag and slip==@slip and confirm_lag==@confirm')
        assert len(ref)==1,(m.name,case)
        exact = ref.iloc[0]
        np.testing.assert_allclose([row["cagr"],row["maxdd"],row["orders"],row["stops"]],
                                  [exact.cagr,exact.maxdd,exact.orders_full,exact.stops_full],rtol=0.,atol=1e-11)
        del book
        if case==CASES[0]:
            match = reference_daily.query('market==@m.name and rule=="U38_STATIC" and bps==15 and lag==0 and slip==0 and confirm_lag==0')
            np.testing.assert_array_equal(match.date.to_numpy(),dates.to_numpy())
            np.testing.assert_allclose(base,match.nav,rtol=0.,atol=1e-13)

        def replay_choice(chooser,features=m.inputs):
            observer = LiveVeto(features,chooser,quote)
            _,b,audit,_ = account(previous,replay,engine,m.name,m.ctx,case,observer)
            curve = b["ledger"][:,0]
            actions = observer.logs
            known = dates.get_loc(actions[0]["date"]) if actions else len(dates)-1
            np.testing.assert_array_equal(base[:known+1],curve[:known+1])
            return curve[begin:].copy(),actions,audit

        if not lag:
            for name,choose in choices.items():
                curve,actions,audit = (base[begin:],[],base_audit) if choose is None else replay_choice(choose)
                outputs["CONTI"].append(summary_line(name,case,curve,base[begin:],actions,audit))
                outputs["NAV"].extend(dict(market=m.name,model=name,cost=bps,date=d,nav=v/curve[0]) for d,v in zip(run_dates,curve))
                outputs["AZIONI"].extend(dict(market=m.name,model=name,cost=bps,lag=0,**r) for r in actions)
                if name in ("VETO_LOCALE","VETO_CONDIVISO"):
                    frozen[name,bps] = list(actions)
            if case==CASES[0]:
                plan = {r["date"]:r["action"] for r in frozen.get(("VETO_LOCALE",bps),[])}
                if best_swap is not None:
                    withheld = best_swap["date"]
                    assert plan.get(withheld)=="SWAP", (m.name,withheld)
                    primary = choices["VETO_LOCALE"]

                    def without_best(event,stamp):
                        return None if stamp==withheld else primary(event,stamp)

                    curve,acts,audit = replay_choice(without_best)
                    outputs["SENSIBILITA"].append(dict(withheld=withheld,ticker=best_swap["ticker"],
                                  matched_log_edge=best_swap["edge"],
                                  **summary_line("VETO_LOCALE_SENZA_MIGLIOR_SWAP",case,curve,base[begin:],acts,audit)))
                if "SWAP" in plan.values():
                    for seed in range(12):
                        curve,acts,audit = replay_choice(switch_for_date(plan,seed))
                        exact = {r["date"]:r["action"] for r in acts}
                        outputs["PLACEBO"].append(dict(seed=seed,skipped=sum(exact.get(d)!=op for d,op in plan.items()),
                                    **summary_line("CASUALE_STESSA_DATA",case,curve,base[begin:],acts,audit)))
        else:
            # Move previously decided actions, without refitting them on a later bar.
            shifted = dict(m.inputs.__dict__)
            delayed = object.__new__(DecisionInputs)
            delayed.__dict__.update(shifted)
            delayed.scores = {k+lag:rr for k,rr in m.scores.items() if k+lag<len(dates)}

            for name in ("VETO_LOCALE","VETO_CONDIVISO"):
                declared = frozen[name,bps]
                plan = {dates[dates.get_loc(r["date"])+lag]:(r["action"],r["ticker"]) for r in declared
                        if dates.get_loc(r["date"])+lag <len(dates)-1}

                def at_open(event,stamp):
                    return next((a for a in event.options if (a.name,m.inputs.names[a.index])==plan.get(stamp)),None)

                curve,actions,audit = replay_choice(at_open,delayed)
                outputs["RITARDO"].append(dict(declared=len(plan),skipped=len(plan)-len(actions),
                                  **summary_line(name,case,curve,base[begin:],actions,audit)))
        print(m.name,case,"conti verificati",flush=True)
    return outputs


def paired_intervals(table):
    """Synced six-month block resampling of realized paired log returns."""

    keys = ["market","model","cost"]
    last = table.date.max()
    assert last.is_month_start
    assert table.groupby(keys).date.max().eq(last).all()
    months = table.date.where(table.date!=last,last-pd.Timedelta(days=1)).dt.to_period("M")
    monthly = table.assign(month=months).groupby(keys+["month"]).nav.last().unstack("model")
    levels = np.log(monthly.div(monthly["U38"],axis=0))
    monthly = levels-levels.groupby(level=[0,1]).shift(fill_value=0.)
    np.testing.assert_allclose(monthly.groupby(level=[0,1]).sum(),levels.groupby(level=[0,1]).last(),atol=1e-12)
    log = monthly.reset_index()
    output = []
    rng = np.random.default_rng(45678)
    for fee,g in log.groupby("cost"):
        for label in MODELS:
            wide = g.pivot(index="month",columns="market",values=label).reindex(columns=GEO).dropna()
            values = wide.to_numpy()
            n = len(values)
            assert n>=12
            ix = np.concatenate([rng.integers(0,n,(4000,1))+np.arange(6) for _ in range((n+5)//6)],axis=1)[:,:n]%n
            repl = 12*values[ix].mean(axis=1)
            groups = {m:(12*values[:,i].mean(),repl[:,i]) for i,m in enumerate(GEO)}
            groups["MEDIA"] = 12*values.mean(),repl.mean(1)
            groups["MINIMO"] = (12*values.mean(0)).min(),repl.min(1)
            for key,(mean,stats) in groups.items():
                low,high = np.quantile(stats,[.025,.975])
                output.append(dict(cost=fee,model=label,market=key,months=n,annual_log_delta=mean,low=low,high=high))
    return pd.DataFrame(output)


def main():
    warnings.simplefilter("ignore",FutureWarning)
    warnings.simplefilter("ignore",RuntimeWarning)
    OUT.mkdir(exist_ok=True)
    source,previous,run27,replay,stage = import_sources(ROOT)
    engine = build_engine(previous.simulate,reentry)
    aux = ROOT/"PERSEO_U40"/"inputs"
    local = pd.read_csv(aux/"LOCAL_SCORES.csv.gz",parse_dates=["signal_date"])
    catalog = pd.read_csv(aux/"TR1846_CLASSIFICATION.csv")
    tradable = set(catalog.loc[catalog.tradable,"isin"])
    assert len(tradable)==1846
    markets = {}
    for name in GEO:
        ctx = new_context(previous,run27,stage,source,name)
        assert ctx[1][-1]==START
        s,c,k = score_table(name,ctx,local,tradable)
        markets[name] = prepare_market(name,ctx,s,c,k,previous,replay,engine)
    local_fits = {name:Predictor(m.items,m.truth) for name,m in markets.items()}
    pool = PanelPredictor(list(markets.values()))
    without = {name:PanelPredictor([v for k,v in markets.items() if k!=name]) for name in markets}
    activation = {name:next(m.days[k] for k in m.items if known_gate(local_fits[name],m.days[k])) for name,m in markets.items()}
    start = max(activation.values())
    print("inizio comune",start.date(),activation,flush=True)

    reference_scores = pd.read_csv(ROOT/"PERSEO_U38"/"verified"/"SUMMARY.csv")
    reference_daily = pd.read_csv(ROOT/"PERSEO_U38"/"verified"/"DAILY.csv",parse_dates=["date"],float_precision="round_trip")
    from collections import defaultdict

    results = defaultdict(list)
    for name,m in markets.items():
        fit = local_fits[name]
        modes = dict(ECON_LOCALE=(fit,ECON),VETO_LOCALE=(fit,RICH),VETO_CONDIVISO=(pool,RICH),VETO_ALTRI_PANIERI=(without[name],RICH))
        matched,classes,forecast = grade_matched(m,modes,start,fit)
        results["APPAIATO"].extend(matched)
        results["DIAGNOSI_VETO"].extend(classes)
        results["PREVISIONI"].extend(forecast)
        results["COPERTURA"].extend(m.coverage)
        results["RAMI"].extend(m.truth.drop(columns=["native","rich"]).to_dict("records"))
        swaps = [r for r in matched if r["model"]=="VETO_LOCALE" and r["action"]=="SWAP"]
        best_swap = max(swaps,key=lambda r:r["edge"],default=None)
        for sheet,values in trials(m,start,modes,previous,replay,engine,reference_scores,reference_daily,best_swap).items():
            results[sheet].extend(values)
    a,b = grade_scores(results["APPAIATO"],results["DIAGNOSI_VETO"])
    results["SINTESI_APPAIATA"].extend(a)
    results["METRICHE_VETO"].extend(b)
    for name,fit in (*local_fits.items(),("TUTTI",pool),*((f"NO_{k}",f) for k,f in without.items())):
        results["FIT"].extend(dict(model=name,**r) for r in fit.audits)
    tables = {name:pd.DataFrame(rows) for name,rows in results.items()}
    assert (tables["FIT"].last_maturity<tables["FIT"].cutoff).all()
    assert (tables["FIT"].n>=WARMUP).all()
    cover = tables["COPERTURA"].dropna(subset=["signal"])
    assert (cover.signal<cover.date).all()
    tables["INTERVALLI"] = paired_intervals(tables["NAV"])
    validation = [float(v[["unit_error","cash_error"]].abs().max().max()) for v in tables.values()
                  if len(v) and "unit_error" in v]
    qa = dict(status="PASS",basket_origins="U38",common_start=start.date().isoformat(),
              activation={k:d.date().isoformat() for k,d in activation.items()},
              matched_states={k:len(m.items) for k,m in markets.items()},branches=len(tables["RAMI"]),
              base_reproduction_checks=12,continuous_runs=len(tables["CONTI"]),
              delayed_runs=len(tables["RITARDO"]),placebos=len(tables["PLACEBO"]),
              sensitivity_runs=len(tables["SENSIBILITA"]),max_order_error=max(validation))
    for name,data in tables.items():
        data.to_csv(OUT/f"{name}.csv",index=False)
    (OUT/"QA.json").write_text(json.dumps(qa,indent=2)+"\n")
    print(qa,flush=True)


if __name__=="__main__":
    main()
