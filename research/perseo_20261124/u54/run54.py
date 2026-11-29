"""Replay fixed and conditional waits after U44 authorizes a post-stop purchase."""

from dataclasses import dataclass
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path("u47_robustezza").resolve()))
from core47 import CASES, GEO, FrozenCore, Recorder, Study, Table, load_prices
from action_engine import BranchRecovery, clone_recovery
from fork import recover_snapshot, snapshot, subperiod

OUT = HERE / "results"
RULES = ("ATTESA_1", "ATTESA_3", "CONFERMA_1_3")
HORIZONS = (5, 21)
EPS = 1e-12


@dataclass(frozen=True)
class Return:
    day: int
    donor: int
    stop: int
    weight: float
    depth: float


def recovery(state):
    controller = state["controller"]
    return controller.source if isinstance(controller, BranchRecovery) else controller


def confirmation(close, last, donor, benchmark):
    return last >= 1 and bool(
        close[last, donor] > close[last - 1, donor]
        and close[last, donor] / close[last - 1, donor]
        > close[last, benchmark] / close[last - 1, benchmark]
    )


class Observations:
    def __init__(self, market):
        raw, _ = load_prices(market.name)
        names = market.inputs.names
        rows = raw.dates.get_indexer(market.days)
        assert (rows >= 0).all()
        positions = [names.index(ticker) for ticker in raw.names]
        self.opens = np.ones((len(rows), len(names)), dtype=bool)
        self.opens[:, positions] = np.isfinite(raw.open[rows])
        self.benchmark = names.index(market.ctx[-1])

    def quoted(self, day, k, target, gross, state):
        needed = (state["units"] > 0.) | (target * gross > 0.)
        if state["at"] >= 0 and state["au"] > 0.:
            needed[state["at"]] = True
        if state["nat"] >= 0 and state["aw"] > 0.:
            needed[state["nat"]] = True
        return bool((self.opens[day, needed] & state["obs"][k, needed]).all())


def candidate(day, target, gross, state, attended):
    controller = recovery(state)
    ids = np.flatnonzero(
        state["pending_reentry"] & controller.release & (state["units"] <= EPS)
        & (target * gross > EPS)
    )
    ids = [j for j in ids if attended.get(j) != controller.stop_day[j]]
    if not ids:
        return None
    donor = int(ids[np.argmax(target[ids])])
    stop = int(controller.stop_day[donor])
    assert 0 <= stop < day
    if state["nat"] == donor and state["aw"] > 0.:
        return None
    return Return(day, donor, stop, float(target[donor] * gross),
                  float(controller.raw_stop[donor] / controller.ref[donor] - 1.))


class Capture:
    def __init__(self, quotes, fixed):
        self.quotes = quotes
        self.fixed = fixed
        self.events = {}

    def before(self, k, target, state):
        self.saved = None
        if k and np.any(state["pending_reentry"] & (state["units"] <= EPS)):
            self.saved = snapshot(state), clone_recovery(state["controller"])
        return self.fixed.before(k, target, state)

    def after(self, k, target, gross, state):
        event = candidate(k, target, gross, state, {})
        if event and self.quotes.quoted(k, k, target, gross, state):
            assert self.saved is not None
            self.events[k] = event, self.saved
        return target, gross


class Wait:
    def __init__(self, rule, quotes, lag, offset=0, only=None):
        self.rule = rule
        self.quotes = quotes
        self.lag = lag
        self.offset = offset
        self.only = only
        self.active = None
        self.attended = {}
        self.started = {}
        self.released = {}
        self.audits = []

    def after(self, k, target, gross, state):
        day = k + self.offset
        if self.active is None:
            if self.only is not None and day != self.only:
                return target, gross
            event = candidate(day, target, gross, state, self.attended)
            if event is None or not self.quotes.quoted(day, k, target, gross, state):
                return target, gross
            self.active = self.started[day] = event
            self.attended[event.donor] = event.stop

        event = self.active
        j = event.donor
        age = day - event.day
        reason = None
        if age:
            if state["e"][k]:
                reason = "PIANO_MENSILE"
            elif target[j] * gross <= EPS:
                reason = "PESO_AZZERATO"
            elif state["nat"] == j and state["aw"] > 0.:
                reason = "QUOTA_DIFENSIVA"
            elif age >= (1 if self.rule == "ATTESA_1" else 3):
                reason = "SCADENZA"
            elif self.rule == "CONFERMA_1_3":
                close = recovery(state).x.close
                last = day - 1 - self.lag
                signal = confirmation(close, last, j, self.quotes.benchmark)
                if self.only is not None:
                    changed = close[:last + 2, [j, self.quotes.benchmark]].copy()
                    changed[-1] = [1e12, 1e-12]
                    assert signal == confirmation(changed, last, 0, 1)
                    self.audits.append(last)
                if signal:
                    reason = "CONFERMA"
        if reason:
            self.released[event.day] = (day, reason, self.quotes.quoted(day, k, target, gross, state))
            self.active = None
            return target, gross

        weights = target * gross
        reserve = weights[j]
        if not age:
            assert abs(reserve - event.weight) <= EPS
        weights[j] = 0.
        remaining = gross - reserve
        np.testing.assert_allclose(weights.sum(), remaining, atol=EPS, rtol=0.)
        return weights / remaining if remaining > EPS else weights, remaining


def fork_event(study, bank, tape, quotes, case, event, saved, end, rule):
    day = event.day
    left = day - 1
    overlay = Wait(rule, quotes, case[-1], left, day) if rule != "U44" else None
    order_log = []
    state, controller = saved
    q = subperiod(bank["q"], left, end + 1)
    q.update(_action_resume=recover_snapshot(state, left), _u47_overlay=overlay,
             _decision_observer=FrozenCore(tape, left),
             _reentry_controller=BranchRecovery(controller, left))
    kw = dict(bank["kwargs"], event_log=None, order_log=order_log, broker_log=None, alarm_log=None)
    select = kw["selection_hook"]
    kw["selection_hook"] = lambda k, *args: select(k + left, *args)
    book = study.engine(q, bank["events"][left:end + 1], **kw)
    if overlay is not None:
        assert overlay.started[day] == event
        release, _, _ = overlay.released[day]
        assert np.all(book["primary_units"][1:release - left, event.donor] <= EPS)
    ticker = bank["q"]["tickers"][event.donor]
    order = next((row["index"] + left for row in order_log
                  if row["kind"] == "REENTRY" and row["ticker"] == ticker), None)
    return book["ledger"][1:, 0], overlay, order


def paired(study, market, case, quotes, bank, tape, nav, events, table):
    days, names = market.days, market.inputs.names
    signal_checks = 0
    for day, (event, saved) in events.items():
        end = day + max(HORIZONS)
        if end >= len(nav):
            continue
        base, _, order = fork_event(study, bank, tape, quotes, case, event, saved, end, "U44")
        np.testing.assert_array_equal(base, nav[day:end + 1])
        assert order == day
        for rule in RULES:
            path, overlay, order = fork_event(study, bank, tape, quotes, case, event, saved, end, rule)
            assert path[0] == base[0] and (path > 0.).all()
            release, reason, observed = overlay.released[day]
            assert order is None or release <= order
            signal_checks += len(overlay.audits)
            for horizon in HORIZONS:
                table.data["EVENTI"].append(dict(
                    market=market.name, date=days[day], stop=days[event.stop], donor=names[event.donor],
                    weight=event.weight, stop_age=day - event.stop, stop_depth=event.depth,
                    rule=rule, horizon=horizon, maturity=days[day + horizon], release=days[release],
                    order=days[order] if order is not None else None, reason=reason, release_observed=observed,
                    wait=release - day, delta_log_nav=float(np.log(path[horizon] / base[horizon]))))
    return signal_checks


def log_waits(market, case, rule, wait, orders, table):
    days, names = market.days, market.inputs.names
    by_ticker = {}
    for row in orders:
        if row["kind"] == "REENTRY":
            by_ticker.setdefault(row["ticker"], []).append(row["index"])
    for day, move in wait.started.items():
        release, reason, observed = wait.released.get(day, (None, "FINE_DATI", False))
        ticker = names[move.donor]
        order = next((idx for idx in by_ticker.get(ticker, []) if idx >= day), None)
        assert order is None or (release is not None and order >= release)
        table.data["ATTESA"].append(dict(
            market=market.name, rule=rule, bps=case[0], lag=case[1], slip=case[2], confirm=case[3],
            date=days[day], stop=days[move.stop], donor=ticker, weight=move.weight,
            release=days[release] if release is not None else None, order=days[order] if order is not None else None,
            reason=reason, release_observed=observed,
            wait=release-day if release is not None else len(days)-1-day))


def main():
    study = Study()
    table = Table()
    archived = pd.read_csv("u52_conferma_coppia/results/NAV.csv", parse_dates=["date"], float_precision="round_trip")
    qa = {"parity": 0, "paired": {}, "signal_checks": 0}
    for name in GEO:
        market, fit, activation, _ = study.market(name)
        quotes = Observations(market)
        tapes = {}
        for case in CASES[:2]:
            recorder = Recorder(market, fit, activation)
            book, _, _ = study.run(market, case, recorder)
            study.check(market, case, book["ledger"][:, 0], False)
            tapes[case[0]] = recorder.tape
            del book
        for case in CASES:
            bps, lag, slip, confirm = case
            tape = tapes[bps]
            if lag:
                tape = np.vstack((tape[:1], tape[:-1]))
            fixed = FrozenCore(tape)
            capture = Capture(quotes, fixed) if case == CASES[0] else None
            book, info, bank = study.run(market, case, capture or fixed, capture, save=True)
            base = book["ledger"][:, 0].copy()
            ref = archived.loc[archived.market.eq(name) & archived.rule.eq("U44") & archived.bps.eq(bps)
                               & archived.lag.eq(lag) & archived.slip.eq(slip) & archived.confirm.eq(confirm)]
            np.testing.assert_array_equal(ref.date, market.days)
            np.testing.assert_array_equal(ref.nav, base)
            qa["parity"] += 1
            def record(rule, account, details, count):
                table.record(market, rule, case, account["ledger"][:, 0], base,
                             dict(details, planned=count, adopted=count,
                                  exposure=float(account["ledger"][:-1, 12].mean()),
                                  turnover=float(account["ledger"][:, 4].sum())))
            record("U44", book, info, 0)
            del book
            if capture is not None:
                orders = {(r["index"], r["ticker"]) for r in bank["kwargs"]["order_log"] if r["kind"] == "REENTRY"}
                stops = {(r["signal_index"], r["ticker"]) for r in bank["kwargs"]["event_log"]}
                for move, _ in capture.events.values():
                    ticker = market.inputs.names[move.donor]
                    assert (move.day, ticker) in orders and (move.stop, ticker) in stops
                qa["signal_checks"] += paired(study, market, case, quotes, bank, tape, base, capture.events, table)
                qa["paired"][name] = sum(k + max(HORIZONS) < len(base) for k in capture.events)
                del capture
            for rule in RULES:
                wait = Wait(rule, quotes, confirm)
                account, details, audit = study.run(market, case, fixed, wait, save=True)
                log_waits(market, case, rule, wait, audit["kwargs"]["order_log"], table)
                last = min(wait.started, default=len(base)-1)
                np.testing.assert_array_equal(account["ledger"][:last + 1, 0], base[:last + 1])
                record(rule, account, details, len(wait.started))
                del account, audit
            print(name, case, qa["paired"].get(name), flush=True)
    OUT.mkdir(exist_ok=True)
    for key, rows in table.data.items():
        pd.DataFrame(rows).to_csv(OUT / f"{key}.csv", index=False)
    (OUT / "QA.json").write_text(json.dumps(qa, indent=2) + "\n")


if __name__ == "__main__":
    main()
