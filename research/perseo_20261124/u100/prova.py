from pathlib import Path
import argparse
import warnings
import numpy as np
import pandas as pd
from rischio import History, weekly, selftest
from panel import frame
from gruppi import run
from conto import simulate


def test(m,cache,out,end):
    selftest()
    dest=out/m
    dest.mkdir(parents=True,exist_ok=True)
    hist=History(m,cache,end)
    weekly_state=weekly(hist,m,dest)
    roster=frame(m,cache,pd.Timestamp(end))
    assert (roster.known<roster.date).all()
    run(hist,roster,weekly_state,dest)
    with np.load(cache/(m+".npz")) as f:
        simulate(hist,f["open"][:len(hist.dates)],m,dest)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market",choices=["EU","USA","TR"])
    p.add_argument("cache",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("end")
    a=p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        test(a.market,a.cache,a.out,a.end)
