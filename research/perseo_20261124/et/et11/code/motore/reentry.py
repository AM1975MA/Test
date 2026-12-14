"""Per-instrument recovery gates for the Perseo U27 simulator."""

from dataclasses import dataclass
import inspect

import numpy as np
import pandas as pd


@dataclass(frozen=True)
class Rule:
    first: int
    deadline: int
    criterion: str = ""
    fraction: float = 0.


RULES = {
    "U27": None,
    "LOCK1": Rule(2, 2),
    "LOCK5": Rule(6, 6),
    "MA5_CAP": Rule(2, 7, "ma"),
    "FAST": Rule(2, 4, "recovery"),
    "LOCAL_FAST": Rule(2, 4, "recovery"),
    "ADAPT": Rule(2, 7, "recovery"),
    "CAUTIOUS": Rule(4, 7, "recovery"),
    "STAGED": Rule(4, 7, "recovery", .5),
    "SHOCK": Rule(2, 4, "recovery"),
    "SHOCK_BREADTH": Rule(2, 4, "recovery"),
    "SHOCK_DEPTH": Rule(2, 4, "recovery"),
    "SHOCK_NO_FAST": Rule(4, 4, "recovery"),
    "REPEAT_STOP": Rule(4, 4, "recovery"),
}


class Inputs:
    def __init__(self, state, benchmark):
        observed = state.get("low_observed", state.get("observed"))
        close = state["C"].astype(float, copy=True)
        close[(~np.isfinite(close)) | (close <= 0)] = np.nan
        if observed is not None:
            close[~observed] = np.nan
        self.close = close
        self.ma = pd.DataFrame(close).rolling(5, min_periods=5).mean().to_numpy()
        self.benchmark = list(state["tickers"]).index(benchmark)
        self.breadth = state["uneg"]
        self.size = close.shape[1]


class Controller:
    def __init__(self, rule, inputs, lag=0, depth_loss=.08, ignore_depth=None):
        self.rule = rule
        self.config = RULES[rule]
        self.x = inputs
        self.lag = lag
        self.depth_loss = depth_loss
        self.ignore_depth = ignore_depth
        self.stop_day = np.full(inputs.size, -1)
        self.release = np.ones(inputs.size, dtype=bool)
        self.first = np.zeros(inputs.size, dtype=int)
        self.deadline = np.zeros(inputs.size, dtype=int)
        self.ref = np.zeros(inputs.size)
        self.raw_stop = np.zeros(inputs.size)
        self.released_by_signal = 0
        self.released_by_time = 0

    def stop(self, day, ticker, raw_fill, reference, mode):
        first = self.config.first
        deadline = self.config.deadline
        if self.rule == "LOCAL_FAST" and mode != 1:
            first = deadline = 4
        previous = self.stop_day[ticker]
        if self.rule == "REPEAT_STOP" and previous >= 0 and day-previous<=10:
            deadline = 7
        self.first[ticker] = first
        self.deadline[ticker] = deadline
        self.stop_day[ticker] = day
        self.release[ticker] = False
        self.ref[ticker] = reference
        self.raw_stop[ticker] = raw_fill
        return first-1

    def availability(self, day, locked):
        pending = np.flatnonzero(~self.release)
        cap = np.ones(self.x.size)
        if not len(pending):
            return cap
        ages = day-self.stop_day[pending]
        first = self.first[pending]
        deadline = self.deadline[pending]
        if self.rule.startswith("SHOCK"):
            stops = self.stop_day[pending]
            # The simulator calls this only after the stop session has closed.
            broad = self.x.breadth[stops] >= .70
            deep = self.raw_stop[pending] <= (1-self.depth_loss)*self.ref[pending]
            if self.ignore_depth is not None:
                ignored_day, ignored_ticker = self.ignore_depth
                deep &= ~((stops==ignored_day) & (pending==ignored_ticker))
            if self.rule == "SHOCK_BREADTH":
                shock = broad
            elif self.rule == "SHOCK_DEPTH":
                shock = deep
            else:
                shock = broad | deep
            first = np.where(shock,4,first)
            deadline = np.where(shock,7,deadline)
        eligible = (ages >= first) & ~locked[pending]
        time = ages >= deadline
        candidate = pending[eligible & ~time]
        observed = day-1-self.lag
        confirmed = self.confirm(candidate, observed)
        self.release[pending[eligible & time]] = True
        self.release[candidate[confirmed]] = True
        self.released_by_signal += int(confirmed.sum())
        self.released_by_time += int((eligible & time).sum())
        cap[pending[~eligible]] = 0.
        cap[candidate[~confirmed]] = self.config.fraction
        return cap

    def confirm(self, ids, last):
        if not len(ids) or last < 2 or not self.config.criterion:
            return np.zeros(len(ids), dtype=bool)
        close = self.x.close
        rising = close[last,ids] > close[last-1,ids]
        if self.config.criterion == "ma":
            return rising & (close[last,ids] > self.x.ma[last,ids])
        bm = self.x.benchmark
        stronger = close[last,ids]/close[last-2,ids] > close[last,bm]/close[last-2,bm]
        retraced = close[last,ids] >= .5*(self.ref[ids]+self.raw_stop[ids])
        return rising & stronger & retraced


def build_engine(original):
    """Install the optional exposure gate without changing unmodified U27."""
    source = inspect.getsource(original)

    def replace(old, new):
        nonlocal source
        if source.count(old) != 1:
            raise RuntimeError(f"Unexpected U27 engine shape near {old!r}")
        source = source.replace(old,new,1)

    replace("    for k in range(D):", """
    controller=q.get('_reentry_controller')
    for k in range(D):""")
    replace(
        "        excluded_weight=float(tar[locked].sum())",
        """        if controller is None:
            allowed=None
            excluded_weight=float(tar[locked].sum())
        else:
            reentry_fraction=controller.availability(k,locked)
            assert (reentry_fraction[locked]==0).all()
            locked=reentry_fraction==0
            allowed=tar*reentry_fraction
            excluded_weight=float(np.dot(tar,1.-reentry_fraction))""",
    )
    replace(
        "            allowed=tar.copy();allowed[locked]=0.;mass=allowed.sum()",
        """            if allowed is None:
                allowed=tar.copy()
                allowed[locked]=0.
            mass=allowed.sum()""",
    )
    replace(
        "        if nat>=0 and locked[nat]:nat=-1",
        """        if nat>=0 and (locked[nat] or (controller is not None and reentry_fraction[nat]<1)):nat=-1""",
    )
    replace(
        "            lock_until[t]=max(lock_until[t],k+(1 if mode in (3,4) else lock_days));pending_reentry[t]=True",
        """            days=(1 if mode in (3,4) else lock_days)
            if controller is not None:
                assert mode in (0,1)
                days=controller.stop(k,t,rawfill,float(PC[k,t]),mode)
            lock_until[t]=max(lock_until[t],k+days)
            pending_reentry[t]=True""",
    )
    scope = dict(original.__globals__)
    exec(compile(source, "<Perseo U30 recovery gate>", "exec"),scope)
    return scope["simulate"]
