"""Independent array-level checks on predictions, later realizations and reference accounts."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from ranking60 import HERE, prices, scores


def verify(market, inputs, out, cache):
    d, names, op, close = prices(market, inputs, cache)
    roster = pd.read_csv(out/"TOP10.csv", parse_dates=["date","end","known"]).query("market==@market")
    pairs = pd.read_csv(out/"COPPIE.csv", parse_dates=["date"]).query("market==@market")
    native = scores(market, inputs)
    checks = 0
    for date, frame in roster.groupby("date"):
        t = d.get_loc(date)
        exit_ix = d.get_loc(frame.end.iloc[0])
        assert (frame.known < date).all() and d[t-1] < date
        stamp = native.loc[native.signal_date < date, "signal_date"].max()
        assert (date-stamp).days <= 7 and frame.known.eq(stamp).all()
        leaders = native.loc[native.signal_date.eq(stamp) & native.ticker.isin(names)].dropna(subset=["score"])
        leaders = leaders.sort_values(["score","ticker"], ascending=[False,True]).head(10)
        assert list(leaders.ticker) == list(frame.ticker)
        known = {}
        for r in frame.itertuples():
            col = pd.Index(names).get_loc(r.ticker)
            before = pd.Series(close[:t, col]).tail(64)
            moves = np.log(before / before.shift()).dropna()
            up = int((moves > 0).sum())
            assert int(r.up) == up and len(moves) == r.n
            np.testing.assert_allclose([r.trend, r.vol], [np.log(before.iloc[-1]/before.iloc[0]), moves.std()],
                                       rtol=1e-10, atol=1e-13, equal_nan=True)
            known[r.ticker] = (r.rank, float(leaders.set_index("ticker").loc[r.ticker, "score"]),
                               len(moves), up, r.trend, r.vol, col)
        expected = set()
        span = leaders.score.max()-leaders.score.min()
        for a, left in known.items():
            for b, right in known.items():
                ra, sa, na, ua, ma, va, ca = left
                rb, sb, nb, ub, mb, vb, cb = right
                if not (0 < rb-ra <= 3 and sa-sb <= .25*span and min(na,nb) >= 57 and ma>0 and mb>0
                        and abs(ma-mb)<=.05 and va>0 and vb>0 and min(va,vb)>=.8*max(va,vb)):
                    continue
                expected.add((a,b))
        evidence = pairs[pairs.date.eq(date)]
        for lag in (0,1):
            subset = evidence[evidence.lag.eq(lag)]
            assert len(subset) == len(expected) and set(zip(subset.hi,subset.lo)) == expected
            for row in subset.itertuples():
                a,b = known[row.hi],known[row.lo]
                assert row.direction==np.sign(a[3]*b[2]-b[3]*a[2])
                actual = np.log(op[exit_ix+lag,[a[-1],b[-1]]])-np.log(op[t+lag,[a[-1],b[-1]]])
                np.testing.assert_allclose(actual, [row.ret_hi,row.ret_lo], atol=1e-13, equal_nan=True)
                checks += 1
    nav = pd.read_csv(out/f"NAV_{market}.csv.gz", float_precision="round_trip").query('role=="U44" and layer=="U44_COMPLETO"')
    ref = pd.read_csv(HERE.parent/"u57/results/NAV.csv", float_precision="round_trip").query('market==@market and rule=="U44"')
    cols = ["bps","lag","slip","confirm","date"]
    joined = nav.merge(ref, on=cols, validate="1:1")
    assert len(joined)==len(nav)==len(ref)
    np.testing.assert_array_equal(joined.nav_x,joined.nav_y)
    b = pd.read_csv(out/f"CONTI_{market}.csv.gz")
    assert len(b)==21 and b[["cash_error","unit_error"]].max().max()<1e-9
    return dict(market=market, months=roster.date.nunique(), candidates=len(roster), pair_lag_checks=checks,
                account_runs=len(b), exact_U44_nav_marks=len(nav), maximum_reconciliation_error=b[["cash_error","unit_error"]].max().max())


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--inputs",type=Path,required=True)
    cli.add_argument("--tr-cache",type=Path,default=Path("cache_tr"))
    opt=cli.parse_args()
    rows=[verify(m,opt.inputs,opt.out,opt.tr_cache) for m in ("USA","EU","TR")]
    (opt.out/"QA.json").write_text(json.dumps(rows,indent=2)+"\n")
