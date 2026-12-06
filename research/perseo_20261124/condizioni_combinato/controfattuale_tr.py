"""Diagnosi storica dei tre piani TR dopo l'attribuzione. Non è una politica eseguibile."""
import argparse
from pathlib import Path
import pandas as pd
from replay_condizioni import OUT, PARENT, WORK, load_csv, save, state
from episodi import rotations, market, build_tapes, simulate, metrics

EPISODES = ["2023-02-09","2024-10-02","2024-11-04"]


def run(inputs):
    m = "TR"
    signals = load_csv(PARENT/"segnali_momenti_TR.csv")
    base = state(m,"full")
    clock = rotations("selezione_regionale.csv",m).index
    plan = base.plans.copy()
    for r in signals.itertuples():
        slot = "a" if plan.at[r.date,"a"]==r.old else "b"
        assert plan.at[r.date,slot]==r.old
        plan.at[r.date,slot]=r.COMBINATO
    cache = WORK/"corrette"
    us = market.macro(inputs,cache)
    mod,engine=market.load_reentry(inputs)
    rows=[]
    for group in [[], *[[x] for x in EPISODES], EPISODES]:
        trial=plan.copy()
        for date in group:
            assert signals.set_index("date").loc[date,"DIREZIONE"]==signals.set_index("date").loc[date,"COMBINATO"]
            trial.loc[date]=base.plans.loc[date]
        acct=market.prepare(m,cache,us,end=base.days[-1],plans=trial)
        assert acct.reserve.target.eq(1).all() and acct.reserve.target_benchmark.eq(0).all()
        tape=build_tapes(acct)[0]["CONTROLLO"]
        nav,orders,audit=simulate(acct,tape,"CONTROLLO",15,0,0,mod,engine)
        result=metrics(nav,orders,clock)
        if not group:
            ref=load_csv(PARENT/"nav_momenti_TR.csv.gz").query("method=='COMBINATO' and bps==15 and lag==0").set_index("date").nav
            assert (nav-ref).abs().max()<2e-6
        rows.append(dict(omit="|".join(group) or "nessuno",**result,ledger_err=audit["max_nav_error"]))
    save(pd.DataFrame(rows),OUT/"controfattuale_TR.csv")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("inputs",type=Path)
    run(p.parse_args().inputs)
