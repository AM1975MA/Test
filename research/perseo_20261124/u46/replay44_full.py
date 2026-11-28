"""Replay the U44 rule from its first usable fit, with U38 in the 2020 warm-up."""

from pathlib import Path
import sys

import pandas as pd


OUT = Path(__file__).resolve().parent / "results"
sys.path.insert(0,str(Path("u45_panieri").resolve()))
from run45 import (CASES, GEO, RICH, ROOT, LiveVeto, Predictor, account, build_engine,
                   import_sources, known_gate, new_context, prepare_market, reentry, score_table)


def main():
    OUT.mkdir(exist_ok=True)
    source, previous, run27, replay, stage = import_sources(ROOT)
    engine = build_engine(previous.simulate,reentry)
    local_input = ROOT/"PERSEO_U40"/"inputs"
    local = pd.read_csv(local_input/"LOCAL_SCORES.csv.gz",parse_dates=["signal_date"])
    catalog = pd.read_csv(local_input/"TR1846_CLASSIFICATION.csv")
    eligible = set(catalog.loc[catalog.tradable,"isin"])
    rows = []
    baselines = []
    for name in GEO:
        context = new_context(previous,run27,stage,source,name)
        score, cover, marks = score_table(name,context,local,eligible)
        market = prepare_market(name,context,score,cover,marks,previous,replay,engine)
        fit = Predictor(market.items,market.truth)
        activation = next(k for k in market.items if known_gate(fit,market.days[k]))
        for case in CASES[:3]:
            _, book, audit, _ = account(previous,replay,engine,name,context,case)
            baselines.extend(dict(market=name,bps=case[0],lag=case[1],date=d,nav=v)
                             for d,v in zip(market.days,book["ledger"][:,0]))
            assert max(audit)<1e-10
        for case in CASES[:2]:
            chooser = lambda event,stamp: fit.choose(event,stamp,RICH)[0]
            observer = LiveVeto(market.inputs,chooser,lambda k:activation<=k<len(market.days)-1)
            _, book, audit, _ = account(previous,replay,engine,name,context,case,observer)
            rows.extend(dict(market=name,rule="U44_LOCALE",bps=case[0],lag=0,date=d,nav=v,
                             activation=market.days[activation]) for d,v in zip(market.days,book["ledger"][:,0]))
            assert max(audit)<1e-10
    pd.DataFrame(rows).to_csv(OUT/"U44_INTERO_NAV.csv",index=False)
    pd.DataFrame(baselines).to_csv(OUT/"U38_INTERO_NAV.csv",index=False)


if __name__=="__main__":
    main()
