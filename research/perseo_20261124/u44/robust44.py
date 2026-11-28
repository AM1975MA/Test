"""Ablations and additional execution checks run after the main U44 experiment."""

import warnings

import numpy as np
import pandas as pd

from run44 import OUT, metrics
from veto import (CASES, RICH, START, U43, DecisionInputs, LiveVeto, Predictor, account,
                  build_engine, context, load_tape, make_labels, official_scores, reentry, replay, run27)


def main():
    warnings.simplefilter("ignore",RuntimeWarning)
    warnings.simplefilter("ignore",FutureWarning)
    q = load_tape(run27.previous)
    days = pd.DatetimeIndex(q["dates"])
    ctx = context(run27.previous,q,days)
    engine = build_engine(run27.previous.simulate,reentry)
    marks = np.flatnonzero(q["events"])
    scores = official_scores(q,days,marks)
    features = DecisionInputs(q,scores,ctx[-1])
    items,truth,_,_ = make_labels(engine,ctx,features,marks)
    model = Predictor(items,truth)
    traces = pd.read_csv(OUT/"AZIONI.csv",parse_dates=["date"]).query('model==@RICH')
    results = pd.read_csv(OUT/"CONTI.csv",parse_dates=["start","end"])
    additional = []
    omitted = []
    delays = []
    archive = pd.read_csv(U43/"DAILY.csv",parse_dates=["date"],float_precision="round_trip").query('market=="USA" and lag==1')

    def trial(case, inputs, chooser, start, end, reference, phase):
        observer = LiveVeto(inputs,chooser,lambda k:start<=k<end)
        _,book,err,_ = account(run27.previous,replay,engine,"USA",ctx,case,observer)
        nav = book["ledger"][:,0]
        own = metrics(nav[start:end+1],days[start:end+1],phase)
        base = metrics(reference[start:end+1],days[start:end+1],phase)
        first = days.get_loc(observer.logs[0]["date"]) if observer.logs else len(days)-1
        np.testing.assert_array_equal(nav[:first+1],reference[:first+1])
        return dict(**own,delta_ret=own["ret"]-base["ret"],delta_dd=own["maxdd"]-base["maxdd"],
                    retains=sum(x["action"]=="RETAIN" for x in observer.logs),
                    swaps=sum(x["action"]=="SWAP" for x in observer.logs),unit_error=err[0],cash_error=err[1])

    def planned(plan, family=None):
        def execute(event,stamp):
            action = plan.get(stamp)
            if action is not None and (family is None or action[0]==family):
                return next((a for a in event.options if (a.name,features.names[a.index])==action),None)
            return None

        return execute

    for case in CASES[:2]:
        cost = case[0]
        _,book,_,_ = account(run27.previous,replay,engine,"USA",ctx,case)
        base = book["ledger"][:,0].copy()
        for phase in ("STORICO","POST_LUGLIO"):
            ref = results.query('cost==@cost and phase==@phase and model==@RICH').iloc[0]
            start,end = (days.get_loc(value) for value in (ref.start,ref.end))
            originally = traces[(traces.cost==cost)&(traces.phase==phase)]
            plan = {r.date:(r.action,r.ticker) for r in originally.itertuples()}
            exact = trial(case,features,planned(plan),start,end,base,phase)
            np.testing.assert_allclose([exact["ret"],exact["maxdd"]],[ref.ret,ref.maxdd],atol=1e-13,rtol=0.)
            for family in ("RETAIN","SWAP"):
                r = trial(case,features,planned(plan,family),start,end,base,phase)
                additional.append(dict(cost=cost,phase=phase,branch=family,**r))
            if phase!="STORICO":
                continue
            solo = []
            for stamp in plan:
                keep = {d:action for d,action in plan.items() if d!=stamp}
                r = trial(case,features,planned(keep),start,end,base,phase)
                solo.append((exact["ret"]-r["ret"],stamp))
                omitted.append(dict(cost=cost,omitted=stamp,action=plan[stamp][0],**r))
            for count in (1,3):
                best = {s for _,s in sorted(solo,reverse=True)[:count]}
                keep = {d:action for d,action in plan.items() if d not in best}
                r = trial(case,features,planned(keep),start,end,base,phase)
                additional.append(dict(cost=cost,phase=phase,branch=f"SENZA_{count}",
                    dates="|".join(sorted(s.date().isoformat() for s in best)),**r))
        print(cost,"ablazioni completate",flush=True)

    for case in CASES[2:]:
        cost = case[0]
        _,book,_,_ = account(run27.previous,replay,engine,"USA",ctx,case)
        base = book["ledger"][:,0].copy()
        start = days.get_loc(START)
        official = archive[archive.bps==cost]
        np.testing.assert_allclose(base[start:]/base[start],official.base,atol=1e-13,rtol=0.)
        # A delayed order is permitted only if the originally declared target is still eligible.
        delayed = DecisionInputs(q,{k+1:value for k,value in scores.items() if k+1<len(days)},ctx[-1])
        for phase in ("STORICO","POST_LUGLIO"):
            ref = results.query('cost==@cost and phase==@phase and model==@RICH').iloc[0]
            a,b = (days.get_loc(value) for value in (ref.start,ref.end))
            original = traces[(traces.cost==cost)&(traces.phase==phase)]
            plan = {days[days.get_loc(r.date)+1]:(r.action,r.ticker) for r in original.itertuples()
                    if days.get_loc(r.date)+1<b}
            r = trial(case,delayed,planned(plan),a,b,base,phase)
            control = metrics(base[a:b+1],days[a:b+1],phase)
            delays.append(dict(cost=cost,phase=phase,lag=case[1],slip=case[2],confirmed_lag=case[3],
               schedules=len(plan),base_ret=control["ret"],base_cagr=control["cagr"],base_dd=control["maxdd"],**r))
        print(cost,"ritardo completato",flush=True)
    for name,rows in (("ABLAZIONI",additional),("OMISSIONI_PIANO",omitted),("STRESS_RITARDO",delays)):
        pd.DataFrame(rows).to_csv(OUT/f"{name}.csv",index=False)


if __name__=="__main__":
    main()
