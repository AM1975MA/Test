"""Compare post-stop destinations on the same Perseo U44 opening and account."""

from dataclasses import dataclass, replace
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

sys.path.insert(0, str(Path("u47_robustezza").resolve()))
from core47 import CASES, GEO, FrozenCore, Recorder, Study, Table, load_prices
from action_engine import BranchRecovery, clone_recovery
from fork import recover_snapshot, snapshot, subperiod
from universe import prepare

OUT = Path(__file__).resolve().parent / "results"
MATCH = "CONTROLLO_INVESTITO"
NATIVE = "NATIVO"
RELATIVE = "FORZA_RELATIVA"
CASH = "CASH"
RULES = (NATIVE, RELATIVE, MATCH, CASH)
HORIZONS = (5, 21)
EPS = 1e-12


@dataclass(frozen=True)
class Move:
    day: int
    end: int
    donor: int
    stop: int
    destination: int


@dataclass(frozen=True)
class Options:
    native: np.ndarray
    relative: np.ndarray
    roster: np.ndarray
    matched: int
    correlation: float
    vol_ratio: float

    def destinations(self):
        return {
            NATIVE: int(self.roster[np.argmax(self.native)]),
            RELATIVE: int(self.roster[np.argmax(.75 * self.native + .25 * self.relative)]),
            MATCH: self.matched,
            CASH: -1,
        }


@dataclass(frozen=True)
class Event:
    move: Move
    options: Options
    known: object
    last_close: int
    month_end: int
    weight: float
    deep: bool
    raw_stop: float
    reference: float
    eligible: np.ndarray
    roster_quoted: np.ndarray
    saved: tuple | None
    controller: object


class MarketData:
    def __init__(self, market, marks):
        self.market = market
        raw, _ = load_prices(market.name)
        stats = prepare(raw)
        ids = raw.dates.get_indexer(market.days)
        assert (ids >= 0).all() and (np.diff(ids) == 1).all()
        lookup = {name: i for i, name in enumerate(market.inputs.names)}
        translation = np.array([lookup[name] for name in raw.names])
        self.open_observed = np.ones((len(raw.dates), len(lookup)), dtype=bool)
        self.open_observed[:, translation] = np.isfinite(raw.open)
        self.log_close = np.full((len(raw.dates), len(lookup)), np.nan)
        self.log_close[:, translation] = np.log(raw.close)
        self.daily = np.diff(self.log_close, prepend=np.full((1, len(lookup)), np.nan), axis=0)
        self.broad = np.log(stats.broad_close)
        self.offset = ids[0]
        self.marks = np.asarray(marks)
        self.available = np.array(sorted(market.scores))
        self.group_dates = np.array(sorted(stats.clusters))
        self.groups = {}
        for day, (members, labels) in stats.clusters.items():
            group = np.full(len(lookup), -1, dtype=int)
            group[translation[members]] = labels
            self.groups[day] = group

    def ranking(self, k, last_close):
        idx = self.available.searchsorted(k, side="right") - 1
        if idx < 0:
            return None
        day = self.available[idx]
        known, scores, _ = self.market.scores[day]
        if known > self.market.days[last_close]:
            idx -= 1
            if idx < 0:
                return None
            day = self.available[idx]
            known, scores, _ = self.market.scores[day]
        if day < self.marks[self.marks.searchsorted(k, side="right") - 1]:
            return None
        assert known <= self.market.days[last_close] < self.market.days[k]
        return known, scores

    def options(self, day, stop, donor, eligible, scores):
        k = self.offset + day
        shock = self.offset + stop - 1
        group_idx = self.group_dates.searchsorted(k + 1, side="right") - 1
        if shock < 0 or shock >= k or group_idx < 0:
            return None
        group = self.groups[self.group_dates[group_idx]]
        if group[donor] < 0:
            return None
        candidates = np.flatnonzero(eligible & np.isfinite(scores))
        order = candidates[np.argsort(-scores[candidates], kind="stable")[:10]]
        if len(order) < 2:
            return None
        history = self.daily[max(0, k - 62):k + 1]
        peer_ids = np.flatnonzero(eligible & (group == group[donor]))
        paired = history[:, peer_ids]
        benchmark = history[:, donor, None]
        common = np.isfinite(paired) & np.isfinite(benchmark)
        count = common.sum(axis=0)
        keep = count >= 40
        if not keep.any():
            return None
        peer_ids = peer_ids[keep]
        common = common[:, keep]
        x = np.where(common, paired[:, keep], 0.)
        y = np.where(common, benchmark, 0.)
        n = count[keep]
        xx = np.sum(x * x, axis=0) - x.sum(axis=0)**2 / n
        yy = np.sum(y * y, axis=0) - y.sum(axis=0)**2 / n
        with np.errstate(invalid="ignore", divide="ignore"):
            ratio = np.sqrt(xx / yy)
            corr = (np.sum(x * y, axis=0) - x.sum(axis=0)*y.sum(axis=0)/n) / np.sqrt(xx * yy)
        fit = np.flatnonzero((corr >= .70) & (ratio >= 2./3.) & (ratio <= 1.50))
        if not len(fit):
            return None
        best = fit[np.lexsort((peer_ids[fit], -corr[fit], abs(np.log(ratio[fit]))))[0]]
        rally = self.log_close[k] - self.log_close[shock]
        valid = (group >= 0) & np.isfinite(rally)
        group_count = np.bincount(group[valid], minlength=group.max() + 1)
        group_sum = np.bincount(group[valid], weights=rally[valid], minlength=len(group_count))
        vol = np.sqrt(np.nansum((history[:, order] - np.nanmean(history[:, order], axis=0))**2, axis=0) /
                      np.maximum(np.isfinite(history[:, order]).sum(axis=0)-1, 1))
        with np.errstate(invalid="ignore", divide="ignore"):
            averages = group_sum[group[order]] / group_count[group[order]]
            strength = (rally[order] - .5 * (averages + self.broad[k] - self.broad[shock])) / (vol * np.sqrt(k-shock))
        measured = (group[order] >= 0) & np.isfinite(strength) & (np.isfinite(history[:, order]).sum(axis=0) >= 40)
        roster = order[measured]
        if len(roster) < 2:
            return None
        return Options(rankdata(scores[roster]), rankdata(strength[measured]), roster, int(peer_ids[best]),
                       float(corr[best]), float(ratio[best]))


class Capture:
    def __init__(self, data, lag, observer, collect):
        self.data = data
        self.lag = lag
        self.observer = observer
        self.collect = collect
        self.saved = None
        self.events = {}
        self.opportunities = {}

    def before(self, k, target, state):
        if k and np.any(state["pending_reentry"] & (state["units"] <= EPS)):
            self.saved = snapshot(state) if self.collect else None
            self.controller = clone_recovery(state["controller"]) if self.collect else None
        return self.observer.before(k, target, state)

    def after(self, k, target, gross, state):
        controller = state["controller"]
        returning = state["pending_reentry"] & controller.release & (state["units"] <= EPS) & (target * gross > EPS)
        if not returning.any() or not k:
            return target, gross
        held = (state["units"] > EPS) | (target * gross > EPS)
        quotes = state["obs"][k] & self.data.open_observed[self.data.offset + k]
        for position in (state["at"], state["nat"]):
            if position >= 0:
                held[position] = True
        if not quotes[held].all():
            return target, gross
        raw = np.flatnonzero(returning)
        donor = int(raw[np.argmax(target[raw])])
        stop = int(controller.stop_day[donor])
        assert 0 <= stop < k
        self.opportunities[k] = {
            "donor": donor, "stop": stop, "returning": len(raw), "status": "NO_COMMON_ROSTER"
        }
        last = k - 1 - self.lag
        rank = self.data.ranking(k, last)
        if rank is None:
            return target, gross
        known, scores = rank
        x = self.data.market.inputs.x
        eligible = (x.is_risky & ~held & ~state["locked"] & ~state["pending_reentry"] &
                    np.isfinite(self.data.log_close[self.data.offset + last]))
        options = self.data.options(last, stop, donor, eligible, scores)
        if options is None:
            return target, gross
        if not quotes[[value for value in options.destinations().values() if value >= 0]].all():
            self.opportunities[k]["status"] = "MISSING_OPEN"
            return target, gross
        following = np.flatnonzero(state["e"][k + 1:])
        month_end = k + 1 + int(following[0]) if len(following) else len(state["e"]) - 1
        move = Move(k, min(k + 21, month_end), donor, stop, donor)
        raw_stop, reference = float(controller.raw_stop[donor]), float(controller.ref[donor])
        self.events[k] = Event(move, options, known, last, month_end, float(target[donor] * gross),
                               raw_stop <= .92 * reference, raw_stop, reference, eligible,
                               quotes[options.roster].copy(), self.saved, self.controller if self.collect else None)
        self.opportunities[k]["status"] = "COMMON"
        return target, gross


class Apply:
    """Move one risk allocation after U44 has determined its investable weight."""

    def __init__(self, moves, data, offset=0):
        self.moves = moves
        self.data = data
        self.offset = offset
        self.active = None
        self.adopted = {}

    def after(self, k, target, gross, state):
        day = k + self.offset
        controller = state["controller"]
        actual = controller.source if isinstance(controller, BranchRecovery) else controller
        new = self.moves.get(day)
        if new is not None:
            donor = new.donor
            if (state["pending_reentry"][donor] and state["units"][donor] <= EPS and
                    actual.stop_day[donor] == new.stop and target[donor] * gross > EPS):
                self.active = new
        move = self.active
        if move is None:
            return target, gross
        donor, destination = move.donor, move.destination
        if day >= move.end or target[donor] * gross <= EPS:
            self.active = None
            return target, gross
        if destination >= 0 and (state["locked"][destination] or state["pending_reentry"][destination] or
                                 target[destination] > EPS or state["nat"] == destination):
            self.active = None
            return target, gross
        if day == move.day:
            needed = (state["units"] > EPS) | (target * gross > EPS)
            for position in (state["at"], state["nat"], destination):
                if position >= 0:
                    needed[position] = True
            quoted = state["obs"][k] & self.data.open_observed[self.data.offset + day]
            if not quoted[needed].all():
                self.active = None
                return target, gross
            self.adopted[day] = float(target[donor] * gross)
        weight = target.copy() * gross
        if destination >= 0:
            weight[destination] = weight[donor]
        weight[donor] = 0.
        if destination >= 0:
            np.testing.assert_allclose(weight.sum(), gross, atol=1e-14, rtol=0.)
            return weight / gross, gross
        reduced = gross - target[donor] * gross
        return (weight / reduced if reduced > EPS else weight), reduced


def episode_branch(study, data, bank, tape, event, destination, end):
    day = event.move.day
    left = day - 1
    q = subperiod(bank["q"], left, end + 1)
    move = replace(event.move, destination=destination)
    plan = {} if destination == move.donor else {day: move}
    overlay = Apply(plan, data, left)
    q.update(_action_resume=recover_snapshot(event.saved, left),
             _reentry_controller=BranchRecovery(event.controller, left),
             _decision_observer=FrozenCore(tape[left:end + 1]),
             _u47_overlay=overlay)
    keywords = dict(bank["kwargs"], event_log=None, order_log=None, broker_log=None, alarm_log=None)
    original = keywords["selection_hook"]
    keywords["selection_hook"] = lambda k, *args: original(k + left, *args)
    book = study.engine(q, bank["events"][left:end + 1], **keywords)
    if plan:
        np.testing.assert_allclose(overlay.adopted[day], event.weight, atol=1e-14, rtol=0.)
        if destination >= 0:
            assert book["ledger"][1, 3] == 1, (study, day, destination)
        assert book["primary_units"][1, move.donor] <= EPS
    return book["ledger"][1:, 0]


def analyze_events(study, data, overlay, nav, bank, tape, table):
    names, days = data.market.inputs.names, data.market.days
    cases = 0
    for day, event in overlay.events.items():
        move = event.move
        if day + max(HORIZONS) >= len(nav):
            continue
        stop = move.stop
        terminal = day + max(HORIZONS)
        base = episode_branch(study, data, bank, tape, event, move.donor, terminal)
        np.testing.assert_array_equal(base, nav[day:terminal + 1])
        chosen = event.options.destinations()
        roster = event.options.roster
        valid = event.roster_quoted
        paths = {}
        for dest in dict.fromkeys((*chosen.values(), *roster[valid])):
            path = episode_branch(study, data, bank, tape, event, dest, terminal)
            assert (path > 0).all() and path[0] == base[0]
            paths[dest] = path
        rnd = np.random.default_rng(530000 + day)
        permuted = [int(roster[np.argmax(.75 * event.options.native + .25 * rnd.permutation(event.options.relative))])
                    for _ in range(24)]
        for horizon in HORIZONS:
            edges = {dest: float(np.log(path[horizon] / base[horizon])) for dest, path in paths.items()}
            for rule, dest in chosen.items():
                table.data["EVENTI"].append(dict(market=data.market.name, date=days[day], stop=days[stop],
                    known=event.known, last_close=days[event.last_close], maturity=days[day + horizon], horizon=horizon,
                    next_month=days[event.month_end], donor=names[move.donor],
                    asset=names[dest] if dest >= 0 else "", deep=event.deep, weight=event.weight, rule=rule,
                    stop_depth=event.raw_stop / event.reference - 1.,
                    delta_log_nav=edges[dest], match_correlation=event.options.correlation,
                    match_vol_ratio=event.options.vol_ratio, roster=len(roster), executable_roster=int(valid.sum()),
                    placebo=np.mean([edges[j] for j in permuted]) if all(j in edges for j in permuted) else np.nan,
                    oracle=max(0., *(edges[j] for j in roster[valid]))))
            for j, ns, rs in zip(roster, event.options.native, event.options.relative):
                if j in edges:
                    table.data["ROSA"].append(dict(market=data.market.name, date=days[day], horizon=horizon,
                        asset=names[j], native=ns, relative=rs, delta_log_nav=edges[j]))
        cases += 1
    return cases


def audit_inputs(data, events):
    anchors = list(events.values())
    positions = np.linspace(0, len(anchors) - 1, num=min(len(anchors), 5), dtype=int)
    for index in positions:
        event = anchors[index]
        move = event.move
        last = event.last_close
        _, scores = data.ranking(move.day, last)
        cutoff = data.offset + last + 1
        arrays = data.log_close, data.daily, data.broad
        try:
            data.log_close, data.daily, data.broad = (arr[:cutoff + 1].copy() for arr in arrays)
            for arr in (data.log_close, data.daily, data.broad):
                arr[cutoff:] *= 1.37
            verified = data.options(last, move.stop, move.donor, event.eligible, scores)
            np.testing.assert_array_equal(verified.roster, event.options.roster)
            np.testing.assert_array_equal(verified.relative, event.options.relative)
            assert verified.destinations() == event.options.destinations()
        finally:
            data.log_close, data.daily, data.broad = arrays
    return len(positions)


def main():
    study = Study()
    table = Table()
    qa = {}
    archived = pd.read_csv("u52_conferma_coppia/results/NAV.csv", parse_dates=["date"], float_precision="round_trip")
    for name in GEO:
        market, fit, activation, marks = study.market(name)
        data = MarketData(market, marks)
        tapes = {}
        for case in CASES[:2]:
            recorder = Recorder(market, fit, activation)
            book, _, _ = study.run(market, case, recorder)
            study.check(market, case, book["ledger"][:, 0], False)
            tapes[case[0]] = recorder.tape
            del book
        qa[name] = {}
        for case in CASES:
            bps, lag, slip, confirm = case
            tape = tapes[bps]
            if lag:
                tape = np.vstack((tape[:1], tape[:-1]))
            frozen = FrozenCore(tape)
            nominal = case == CASES[0]
            capture = Capture(data, confirm, frozen, nominal)
            book, info, bank = study.run(market, case, capture, capture, save=True)
            base = book["ledger"][:, 0].copy()
            ref = archived.loc[archived.market.eq(name) & archived.rule.eq("U44") & archived.bps.eq(bps) &
                               archived.lag.eq(lag) & archived.slip.eq(slip) & archived.confirm.eq(confirm)]
            np.testing.assert_array_equal(ref.date, market.days)
            np.testing.assert_array_equal(ref.nav, base)
            actual_entries = {(row["index"], row["ticker"]) for row in bank["kwargs"]["order_log"]
                              if row["kind"] == "REENTRY"}
            actual_stops = {(row["signal_index"], row["ticker"]) for row in bank["kwargs"]["event_log"]}
            for k, opportunity in capture.opportunities.items():
                donor = opportunity["donor"]
                donor_name = market.inputs.names[donor]
                assert (k, donor_name) in actual_entries, (name, case, k, donor_name)
                assert (opportunity["stop"], donor_name) in actual_stops
                event = capture.events.get(k)
                picks = {} if event is None else {
                    key: market.inputs.names[value] for key, value in event.options.destinations().items() if value >= 0
                }
                table.data["COPERTURA"].append(dict(market=name, bps=bps, lag=lag, slip=slip, confirm=confirm,
                    date=market.days[k], donor=donor_name,
                    stop=market.days[opportunity["stop"]], returning=opportunity["returning"],
                    status=opportunity["status"], **picks))
            names = np.asarray(market.inputs.names)
            cash = np.array(["CASH_" in ticker for ticker in names])
            opens = market.ctx[0]["O"][1:, cash]

            def extras(account):
                balances = (account["defensive_units"][:-1, cash] * opens).sum(axis=1) + account["free_cash"][:-1]
                return dict(turnover=float(account["ledger"][:, 4].sum()),
                            cash_share=float(np.mean(balances / account["ledger"][:-1, 17])),
                            defensive_share=float(np.mean(1. - account["ledger"][:-1, 12])))
            table.record(market, "U44", case, base, base, dict(info, **extras(book), planned=0, adopted=0))
            del book
            outcome = dict(reentry_orders=len(actual_entries), returns=len(capture.opportunities), common=len(capture.events))
            if nominal:
                outcome["paired"] = analyze_events(study, data, capture, base, bank, tape, table)
                outcome["future_checks"] = audit_inputs(data, capture.events)
            for rule in RULES:
                plans = {k: replace(event.move, destination=event.options.destinations()[rule])
                         for k, event in capture.events.items()}
                overlay = Apply(plans, data)
                book, details, _ = study.run(market, case, FrozenCore(tape), overlay)
                nav = book["ledger"][:, 0]
                for day, weight in overlay.adopted.items():
                    move = plans[day]
                    table.data["APPLICAZIONI"].append(dict(
                        market=name, rule=rule, bps=bps, lag=lag, slip=slip, confirm=confirm, date=market.days[day],
                        stop=market.days[move.stop], donor=market.inputs.names[move.donor],
                        asset=market.inputs.names[move.destination] if move.destination >= 0 else "", weight=weight))
                table.record(market, rule, case, nav, base,
                             dict(details, **extras(book), planned=len(plans), adopted=len(overlay.adopted)))
                assert not plans or np.array_equal(nav[:min(plans) + 1], base[:min(plans) + 1])
                del book
            qa[name][str(case)] = outcome
            print(name, case, outcome, flush=True)
    OUT.mkdir(exist_ok=True)
    for key, rows in table.data.items():
        pd.DataFrame(rows).to_csv(OUT / f"{key}.csv", index=False)
    (OUT / "QA.json").write_text(json.dumps(qa, indent=2) + "\n")


if __name__ == "__main__":
    main()
