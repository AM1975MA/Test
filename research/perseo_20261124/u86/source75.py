"""Reproduce the original U75 baseline at both cost levels."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent/"u75"))
from conti import CASES, planned, simulate
from dati import curves, read
from studio import stats

def run():
    u75=HERE.parent/"u75"
    signals=read(u75/"SEGNALI.csv",parse_dates=["date","known"])
    prices=read(u75/"BENCHMARK.csv.gz",parse_dates=["date"])
    official=read(u75/"SINTESI.csv")
    books=[]
    references=[]
    for (market,bps),base in curves().items():
        case=next(c for c in CASES if c.fee==bps and c.delay==0)
        rows=signals.query("market==@market and bps==@bps")
        rules=planned(rows,base.index,"CONFERMA",0)
        bench=prices[prices.market==market].set_index("date").open
        full=simulate(base,bench,rules,case)
        nav=full.nav
        references.append(pd.DataFrame({"date":base.index,"core":base.to_numpy(),"benchmark":bench.to_numpy(),
                             "risk_weight":full.active_u44.to_numpy(),"index_weight":full.active_benchmark.to_numpy(),
                             "market":market,"bps":bps}))
        truth=official.query('market==@market and case==@case.name and method=="CONFERMA" and window=="INTERO"').iloc[0]
        s=stats(nav)
        np.testing.assert_allclose([s["cagr"],s["maxdd"]],[truth.cagr,truth.maxdd],atol=1e-10)
        if bps==15:
            other=read(u75/f"NAV_{market}.csv.gz",parse_dates=["date"]).query('method=="CONFERMA"').set_index("date")
            np.testing.assert_allclose(nav,other.nav,rtol=1e-11)
        books.append(nav.rename("nav").reset_index().assign(market=market,bps=bps))
    out=HERE/"results"
    out.mkdir(exist_ok=True)
    pd.concat(references).to_csv(out/"BASE_RISERVA.csv.gz",index=False,float_format="%.15g",compression={"method":"gzip","mtime":0})
    pd.concat(books).to_csv(out/"BASE_U75.csv.gz",index=False,float_format="%.15g",compression={"method":"gzip","mtime":0})

if __name__=="__main__":
    run()
