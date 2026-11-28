"""Build ex-ante controls, replay the gate and write its chronological audit."""

import json
from pathlib import Path
import warnings

import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from veto import (CASES, ECON, HARM_LEVEL, KEEP, MODEL_NAMES, NATIVE, RICH, START, U43,
                  DecisionInputs, LiveVeto, Predictor, account, build_engine, context, load_tape,
                  make_labels, official_scores, reentry, replay, run27)


OUT = Path(__file__).resolve().parent/"results"


def retain(event,stamp):
    return next((a for a in event.options if a.name=="RETAIN"),None)


def rank3(event,stamp):
    return next((a for a in event.options if a.name=="SWAP"),None)


def metrics(values,days,ph):
    ret = float(values[-1]/values[0]-1.)
    maxdd = float((values/np.maximum.accumulate(values)-1).min())
    years = (days[-1]-days[0]).days/365.2425
    return dict(ret=ret,maxdd=maxdd,cagr=(1+ret)**(1/years)-1 if ph!="POST_LUGLIO" else np.nan)


def expected_stats(items,truth,model,dates,enabled):
    decisions = []
    forecasts = []
    class_rows = []
    indexed = truth.set_index(["day","action","destination"])
    byday = truth.groupby("day")
    for k in enabled:
        if k not in items:
            continue
        event = items[k][0]
        stamp = dates[k]
        ph = "STORICO" if stamp<START else "POST_LUGLIO"
        rows = byday.get_group(k)
        possible = [None,*event.options]
        oracle = max(possible,key=lambda v: indexed.at[(k,v.name,v.index),"u"] if v is not None else 0.)
        choices = {"U38":None,"RETAIN05":retain(event,stamp),"RANK3":rank3(event,stamp),"ORACLE":oracle}
        for name in MODEL_NAMES:
            chosen,weak,p = model.choose(event,stamp,name)
            choices[name] = chosen
            for op,u,harm in p:
                forecasts.append(dict(date=stamp,phase=ph,model=name,action=op.name,ticker=rows.loc[rows.destination.eq(op.index),"ticker"].iloc[0],
                    rank=op.rank,score=u,p_harm=harm,p_weak=weak,chosen=op is chosen,
                    net_actual=indexed.at[(k,op.name,op.index),"edge_cycle"],
                    utility_actual=indexed.at[(k,op.name,op.index),"u"]))
            if name!=ECON and k in model.weak.index and np.isfinite(weak):
                cutoff=min(stamp,START)
                earlier = model.weak[model.weak.maturity<cutoff]
                class_rows.append(dict(date=stamp,phase=ph,model=name,probability=weak,
                      base_rate=float(earlier.weak.mean()),truth=bool(model.weak.at[k,"weak"]),
                      swaps=int(model.weak.at[k,"choices"])))
        for name,op in choices.items():
            r = None if op is None else indexed.loc[(k,op.name,op.index)]
            decisions.append(dict(date=stamp,phase=ph,model=name,action=KEEP if op is None else op.name,
                 ticker="" if op is None else r.ticker, edge5=0. if r is None else float(r.edge5),
                 edge_cycle=0. if r is None else float(r.edge_cycle),
                 utility=0. if r is None else float(r.u),
                 dd=0. if r is None else float(r.delta_dd),partial=bool(rows.is_partial.iloc[0])))
    out = pd.DataFrame(decisions)
    rows = []
    for (phase,name),g in out.groupby(["phase","model"],sort=True):
        moves = g[g.action!=KEEP]; bad = moves[moves.edge_cycle<0.]; severe = moves.edge_cycle<HARM_LEVEL
        rows.append(dict(phase=phase,model=name,n=len(g),trades=len(moves),retain=int(moves.action.eq("RETAIN").sum()),
            swaps=int(moves.action.eq("SWAP").sum()),false=len(bad),severe=int(severe.sum()),
            mean_u=g.utility.mean(),mean_u_if_changed=moves.utility.mean(),
            mean_cycle=g.edge_cycle.mean(),loss_if_false=bad.edge_cycle.mean(),
            sum_false_losses=bad.edge_cycle.sum(),minimum=moves.edge_cycle.min()))
    return out,pd.DataFrame(rows),pd.DataFrame(forecasts),pd.DataFrame(class_rows)


def grade_gate(class_rows):
    report = []
    for (phase,name),g in class_rows.groupby(["phase","model"],sort=True):
        y = g.truth.astype(int)
        pred = g.probability>=.55
        report.append(dict(phase=phase,model=name,n=len(g),weak=int(y.sum()),alerts=int(pred.sum()),
            true_positive=int((pred&g.truth).sum()),false_positive=int((pred&~g.truth).sum()),
            brier=float(np.mean((g.probability-y)**2)),brier_prior=float(np.mean((g.base_rate-y)**2)),
            auc=roc_auc_score(y,g.probability) if y.nunique()>1 else np.nan))
    return pd.DataFrame(report)


def causal_audit(q,ctx,scores,engine,baseline_inputs,model,truth,items):
    dates = baseline_inputs.dates
    cut = dates.get_loc(START)
    changed = dict(q)
    for field in ("O","C","L"):
        changed[field] = q[field].copy()
        changed[field][cut:] *= np.linspace(.74,1.29,len(q["tickers"]))
    mutated = DecisionInputs(changed,scores,ctx[-1])
    for a,b in ((mutated.gaps,baseline_inputs.gaps),(mutated.breadth,baseline_inputs.breadth),
                (mutated.x.vol,baseline_inputs.x.vol),(mutated.x.dd21,baseline_inputs.x.dd21)):
        np.testing.assert_array_equal(a[:cut+1],b[:cut+1])

    class Probe:
        def __init__(self):
            self.compared = 0

        def before(self,k,target,held):
            if k>cut or k not in items:
                return target
            a = items[k][0]
            b = mutated.event(k,target,held)
            assert b is not None
            np.testing.assert_array_equal(a.rich,b.rich)
            assert [j.index for j in a.options]==[j.index for j in b.options]
            for old,new in zip(a.options,b.options):
                np.testing.assert_array_equal(old.rich,new.rich)
            self.compared += 1
            return target

    probe = Probe()
    account(run27.previous,replay,engine,"USA",ctx,CASES[0],probe)
    distort = truth.copy()
    unknown = distort.maturity>=START
    distort.loc[unknown,"edge_cycle"] -= 2.
    distort.loc[unknown,"u"] += 2.
    mutant = Predictor(items,distort)
    for k,item in items.items():
        if dates[k]<START:
            continue
        base_gate,a = model.scores(item[0],dates[k],RICH)
        gate,b = mutant.scores(item[0],dates[k],RICH)
        np.testing.assert_equal(base_gate,gate)
        np.testing.assert_array_equal(np.array([t[1:] for t in a]),np.array([t[1:] for t in b]))
    return probe.compared


def switch_for_date(decision,seed):
    def choose(event,stamp):
        op = decision.get(stamp)
        if op=="RETAIN":
            return retain(event,stamp)
        if op=="SWAP":
            candidates = [a for a in event.options if a.name=="SWAP"]
            if candidates:
                rng = np.random.default_rng([seed,stamp.toordinal()])
                return candidates[int(rng.integers(0,len(candidates)))]
        return None

    return choose


def run_continuous(previous,engine,ctx,inputs,model,activation):
    q,dates,*_ = ctx
    cut = dates.get_loc(START)
    ref = pd.read_csv(U43/"DAILY.csv",parse_dates=["date"],float_precision="round_trip").query('market=="USA" and lag==0')
    navs = []
    ledger = []
    trace = []
    placebo = []
    differences = []
    omitted = []
    for case in CASES[:2]:
        fee = case[0]
        _,book,err,_ = account(previous,replay,engine,"USA",ctx,case)
        reference = book["ledger"][:,0].copy()
        archive = ref[ref.bps==fee]
        np.testing.assert_array_equal(archive.date.to_numpy(),dates[cut:].to_numpy())
        np.testing.assert_allclose(reference[cut:]/reference[cut],archive.base,rtol=0.,atol=1e-13)
        for phase,start,end in (("STORICO",activation,cut),("POST_LUGLIO",cut,len(dates)-1)):
            enabled = lambda j:start<=j<end
            base = reference[start:end+1]
            bt = metrics(base,dates[start:end+1],phase)
            primary = None
            variants = [("U38",None),("RETAIN05",retain),("RANK3",rank3)]
            variants.extend((name,lambda a,d,n=name:model.choose(a,d,n)[0]) for name in MODEL_NAMES)
            for name,choose in variants:
                if choose is None:
                    nav = base
                    active = []
                    terr = err
                else:
                    observer = LiveVeto(inputs,choose,enabled)
                    _,a,terr,_=account(previous,replay,engine,"USA",ctx,case,observer)
                    full = a["ledger"][:,0]
                    active = observer.logs
                    first = dates.get_loc(active[0]["date"]) if active else len(dates)-1
                    np.testing.assert_array_equal(reference[:first+1],full[:first+1])
                    nav = full[start:end+1]
                if name=="RETAIN05" and phase=="POST_LUGLIO":
                    np.testing.assert_allclose(nav/nav[0],archive.candidate,rtol=0.,atol=1e-13)
                if name==RICH:
                    primary = active
                m = metrics(nav,dates[start:end+1],phase)
                ledger.append(dict(cost=fee,phase=phase,model=name,start=dates[start],end=dates[end],**m,
                    swaps=sum(r["action"]=="SWAP" for r in active),retains=sum(r["action"]=="RETAIN" for r in active),
                    delta=m["ret"]-bt["ret"],delta_dd=m["maxdd"]-bt["maxdd"],
                    unit_error=terr[0],cash_error=terr[1]))
                navs.extend(dict(cost=fee,phase=phase,model=name,date=d,nav=v/nav[0]) for d,v in zip(dates[start:end+1],nav))
                trace.extend(dict(cost=fee,phase=phase,model=name,**x) for x in active)
                if name in MODEL_NAMES and active:
                    differences.append(dict(cost=fee,phase=phase,model=name,dates=len(active),earliest=active[0]["date"]))
            plan = {r["date"]:r["action"] for r in primary}
            if not any(action=="SWAP" for action in plan.values()):
                continue
            for seed in range(12):
                observer = LiveVeto(inputs,switch_for_date(plan,seed),enabled)
                _,a,terr,_ = account(previous,replay,engine,"USA",ctx,case,observer)
                nav = a["ledger"][start:end+1,0]
                m = metrics(nav,dates[start:end+1],phase)
                achieved = {r["date"]:r["action"] for r in observer.logs}
                placebo.append(dict(cost=fee,phase=phase,seed=seed,**m,delta=m["ret"]-bt["ret"],
                    skipped=sum(achieved.get(d)!=a for d,a in plan.items()),unit_error=terr[0],cash_error=terr[1]))
            # Remove each actual primary swap, preserve all decisions around it and rerun.
            for event in primary:
                if event["action"]!="SWAP":
                    continue
                day = event["date"]
                observer = LiveVeto(inputs,lambda a,d:None if d==day else model.choose(a,d,RICH)[0],enabled)
                _,a,terr,_=account(previous,replay,engine,"USA",ctx,case,observer)
                nav = a["ledger"][start:end+1,0]
                m = metrics(nav,dates[start:end+1],phase)
                omitted.append(dict(cost=fee,phase=phase,omitted=day,**m,delta=m["ret"]-bt["ret"],
                     unit_error=terr[0],cash_error=terr[1]))
            print("replay",fee,phase,len(primary),len([d for d in plan.values() if d=="SWAP"]),flush=True)
    keys = ("CONTI","NAV","AZIONI","PLACEBO","INIZIO_AZIONI","OMISSIONI")
    return {k:pd.DataFrame(v) for k,v in zip(keys,(ledger,navs,trace,placebo,differences,omitted))}


def main():
    warnings.simplefilter("ignore",RuntimeWarning)
    warnings.simplefilter("ignore",FutureWarning)
    OUT.mkdir(exist_ok=True)
    previous = run27.previous
    q = load_tape(previous)
    days = pd.DatetimeIndex(q["dates"])
    marks = np.flatnonzero(q["events"])
    source = official_scores(q,days,marks)
    inputs = DecisionInputs(q,source,previous.BM["USA"])
    engine = build_engine(previous.simulate,reentry)
    ctx = context(previous,q,days)
    items,truth,_,err = make_labels(engine,ctx,inputs,marks)
    model = Predictor(items,truth)
    activation = next(k for k in items if "SWAP" in model.fit(days[k],RICH)[0] and model.fit(days[k],RICH)[1] is not None)
    print("etichette",len(items),len(truth),"prima data",days[activation].date(),flush=True)
    checked = causal_audit(q,ctx,source,engine,inputs,model,truth,items)
    matched,aggregate,forecast,classes = expected_stats(items,truth,model,days,marks[marks>=activation])
    tables = dict(RAMI=truth,DECISIONI_APPAIATE=matched,SINTESI_APPAIATA=aggregate,PREVISIONI=forecast,
                  VETO_PREVISIONI=classes,VETO_METRICHE=grade_gate(classes))
    tables.update(run_continuous(previous,engine,ctx,inputs,model,activation))
    audits = pd.DataFrame(model.audits).drop_duplicates()
    assert (audits.last_maturity<audits.cutoff).all()
    assert audits.cutoff.max()==START
    tables["FIT"] = audits
    for name,table in tables.items():
        if name=="RAMI":
            table = table.copy()
            for col in ("native","rich"):
                table[col] = table[col].map(lambda a:json.dumps(a.tolist(),separators=(",",":")))
        table.to_csv(OUT/f"{name}.csv",index=False)
    validations = [table[["unit_error","cash_error"]].abs().max().max() for table in tables.values()
                   if not table.empty and "unit_error" in table]
    qa = dict(status="PASS",nominal_months=len(marks),matched_decisions=len(items),branches=len(truth),
              first_date=days[activation].date().isoformat(),freeze=START.date().isoformat(),
              input_mutation_states=checked,continuous_accounts=len(tables["CONTI"]),
              placebo_accounts=len(tables["PLACEBO"]),omission_accounts=len(tables["OMISSIONI"]),
              max_account_error=float(max(*err,*validations)))
    (OUT/"QA.json").write_text(json.dumps(qa,indent=2)+"\n")
    print(qa,flush=True)


if __name__=="__main__":
    main()
