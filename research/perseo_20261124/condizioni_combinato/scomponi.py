"""Attribuisce COMBINATO meno DIREZIONE alle tre modalità di disaccordo.
Valore di Shapley sulla crescita log finale, media di tutti i sei ordini di abilitazione.
"""
import argparse
from itertools import permutations
from pathlib import Path
import numpy as np
import pandas as pd

from replay_condizioni import OUT, PARENT, WORK, load_csv, save, state
from episodi import rotations, market, build_tapes, simulate, metrics

GROUPS = ["veto", "aggiunge", "sostituto_diverso"]


def run(name,inputs):
    signals = load_csv(PARENT/f"segnali_momenti_{name}.csv")
    base = state(name,"full")
    clock = rotations("selezione_regionale.csv",name).index
    refs = load_csv(PARENT/f"nav_momenti_{name}.csv.gz").query("bps==15 and lag==0").pivot(index="date", columns="method",values="nav")
    cache = WORK/"corrette"
    us = market.macro(inputs,cache)
    mod,engine=market.load_reentry(inputs)
    values,rows = {},[]
    for mask in range(8):
        plan = base.plans.copy()
        for r in signals.itertuples():
            slot = "a" if plan.at[r.date,"a"]==r.old else "b"
            assert plan.at[r.date,slot]==r.old
            chosen = r.DIREZIONE
            if r.DIREZIONE != r.COMBINATO:
                bit = 0 if r.COMBINATO==r.old else (1 if r.DIREZIONE==r.old else 2)
                if mask & (1<<bit):
                    chosen=r.COMBINATO
            plan.at[r.date,slot]=chosen
        account=market.prepare(name,cache,us,end=base.days[-1],plans=plan)
        assert account.reserve.target.eq(1).all() and account.reserve.target_benchmark.eq(0).all()
        tape=build_tapes(account)[0]["CONTROLLO"]
        nav,orders,audit=simulate(account,tape,"CONTROLLO",15,0,0,mod,engine)
        if mask in [0,7]:
            ref="DIREZIONE" if mask==0 else "COMBINATO"
            assert (refs[ref]-nav).abs().max()<2e-6
        values[mask]=np.log(nav.iloc[-1]/nav.iloc[0])
        rows.append(dict(market=name,mask=mask,**metrics(nav,orders,clock)))
    out = np.zeros(3)
    for perm in permutations(range(3)):
        mask=0
        for bit in perm:
            new_mask=mask|(1<<bit)
            out[bit]+=(values[new_mask]-values[mask])/6
            mask=new_mask
    assert np.isclose(out.sum(),values[7]-values[0],atol=1e-12)
    save(pd.DataFrame(rows),OUT/f"conti_attribuzione_{name}.csv")
    save(pd.DataFrame(dict(market=name,azione=GROUPS,log_difference=out)),OUT/f"contributo_azioni_{name}.csv")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market",choices=["USA","EU","TR"])
    p.add_argument("inputs",type=Path)
    a=p.parse_args()
    run(a.market,a.inputs)
