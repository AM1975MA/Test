"""Replay a single intra-month rotation after relative cluster leadership changes."""

import argparse
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(Path("u47_robustezza").resolve()), str(HERE.parent / "u51")]
from core47 import CASES, FrozenCore, Recorder, Study, load_prices
from run51 import RankedCore, Rotation
from run58 import outcome
from universe import cluster_sample

EVENT = "CAMBIO_LEADERSHIP"
FIXED = "CALENDARIO_STESSI_MESI"
ALL = "CALENDARIO_TUTTI"


def leader(market, marks, chosen, roster):
    raw, _ = load_prices(market.name)
    days = market.days
    old = pd.DatetimeIndex(raw.dates)
    close = pd.DataFrame(raw.close, index=old)
    momentum = (close.shift(1) / close.shift(22) - 1).to_numpy()
    daily = np.log(close).diff().to_numpy()
    fresh = close.ffill(limit=2).shift(1).notna().to_numpy()
    weeks = days.isocalendar().week.to_numpy()
    tradable = {name: int(i) for i, name in enumerate(market.inputs.names) if market.inputs.x.is_risky[i]}
    raw_lut = {name: j for j, name in enumerate(raw.names)}
    rotations = {arm: {} for arm in (EVENT, FIXED, ALL)}
    rows = []
    for s in chosen.itertuples():
        k = days.get_loc(s.date)
        if k not in marks or s.a not in tradable or s.b not in tradable:
            continue
        next_mark = marks[np.searchsorted(marks, k, side="right")]
        weekly = [i for i in range(k + 1, next_mark - 4) if weeks[i] != weeks[i - 1]][:3]
        if len(weekly) < 2:
            continue
        old_k = old.get_loc(s.date)
        members, groups, _ = cluster_sample(daily[max(0, old_k - 126):old_k], fresh[old_k])
        group_book = dict(zip(members, groups))
        j = raw_lut[s.a]
        if j not in group_book:
            continue
        first_group = group_book[j]
        candidates = roster[roster.date.eq(s.date)].sort_values(["native", "ticker"], ascending=[False, True])
        assert candidates.rank_known.eq(s.known).all() and s.known < s.date
        alternative = next((t for t in candidates.ticker if t not in {s.a, s.b} and t in tradable
                            and raw_lut[t] in group_book and group_book[raw_lut[t]] != first_group), None)
        if alternative is None:
            continue
        candidate = raw_lut[alternative]
        challenger_group = group_book[candidate]
        names_a = members[groups == first_group]
        names_c = members[groups == challenger_group]

        def spread(d):
            day = old.get_loc(days[d])
            a = momentum[day, names_a]
            b = momentum[day, names_c]
            if 2 * np.isfinite(a).sum() < len(a) or 2 * np.isfinite(b).sum() < len(b):
                return np.nan, np.nan
            return np.nanmedian(b) - np.nanmedian(a), momentum[day, candidate]

        initial, _ = spread(k)
        if not np.isfinite(initial):
            continue
        pairs = [(i, *spread(i)) for i in weekly]
        event = next((i for i, diff, rival in pairs if initial <= 0 and diff >= .03 and rival > 0), None)
        if sum(np.isfinite(x[1]) for x in pairs) < 2:
            continue
        fixed = weekly[1]
        rotation = Rotation(int(next_mark), ((tradable[s.a], tradable[alternative]),))
        rotations[ALL][fixed] = rotation
        if event is not None:
            rotations[EVENT][event] = rotation
            rotations[FIXED][fixed] = rotation
        for i, diff, rival in pairs:
            d = old.get_loc(days[i])
            assert old[d - 1] < days[i]
            rows.append(dict(market=market.name, month=s.date, known=s.known, review=days[i],
                last_close=old[d - 1], next_month=days[next_mark], a=s.a, b=s.b, challenger=alternative,
                a_cluster=len(names_a), challenger_cluster=len(names_c), initial_spread=initial,
                spread=diff, challenger_momentum=rival, signal=i == event, fixed=i == fixed))
    assert len(rotations[EVENT]) == len(rotations[FIXED])
    return rotations, rows


class Switch(RankedCore):
    """Decide once on the scheduled opening. Let the usual engine handle subsequent stops."""

    def __init__(self, tape, rotations, lag):
        super().__init__(tape, rotations, lag)
        self.admitted = set()

    def before(self, k, target, held):
        plan = self.plans.get(k)
        if plan is not None:
            donor, rival = plan.transfers[0]
            active = self.tape[k]
            available = (active[donor] > 1e-12 and active[rival] <= 1e-12
                         and held["lock_until"][[donor, rival]].max() < k
                         and not held["pending_reentry"][[donor, rival]].any()
                         and held["obs"][k, [donor, rival]].all())
            if available:
                self.admitted.add(k)
            else:
                plan = self.plans.pop(k)
                original = super().before(k, target, held)
                self.plans[k] = plan
                return original
        return super().before(k, target, held)

    def fills(self, inventory):
        return sum(inventory[k, self.plans[k].transfers[0][1]] > 1e-12 for k in self.admitted)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    u51 = Path("u51_ranking_integrale/results")
    chosen = pd.read_csv(u51 / "SCELTE.csv", parse_dates=["date", "known"]).query('bps==15 and rule=="NATIVO"')
    roster = pd.read_csv(u51 / "PREVISIONI.csv", parse_dates=["date", "rank_known"])
    reference = pd.read_csv(HERE.parent / "u57/results/NAV.csv", parse_dates=["date"], float_precision="round_trip")
    study = Study()
    tables = defaultdict(list)
    for name in ("USA", "EU", "TR"):
        market, fit, activation, marks = study.market(name)
        rotations, checks = leader(market, marks, chosen[chosen.market.eq(name)], roster[roster.market.eq(name)])
        tables["CONTROLLI_SETTIMANALI"].extend(checks)
        tapes = {}
        for case in CASES[:2]:
            observer = Recorder(market, fit, activation)
            baseline, _, _ = study.run(market, case, observer)
            tapes[case[0]] = observer.tape
            del baseline
        for case in CASES:
            bps, lag, slip, confirm = case
            tape = tapes[bps]
            if lag:
                tape = np.vstack((tape[:1], tape[:-1]))
            ref = reference.query('market==@name and rule=="U44" and bps==@bps and lag==@lag '
                                  'and slip==@slip and confirm==@confirm')
            np.testing.assert_array_equal(ref.date, market.days)
            for label, plans in (("U44", {}), *rotations.items()):
                observer = FrozenCore(tape) if label == "U44" else Switch(tape, plans, lag)
                book, info, _ = study.run(market, case, observer)
                path = book["ledger"]
                if label == "U44":
                    np.testing.assert_array_equal(path[:, 0], ref.nav)
                else:
                    first = min(observer.admitted, default=len(path) - 1)
                    np.testing.assert_array_equal(path[:first + 1, 0], ref.nav.iloc[:first + 1])
                vals = outcome(market.days, path, 0, len(path) - 1, True)
                fills = 0 if label == "U44" else observer.fills(book["primary_units"])
                tables["CONTI_SETTIMANALI"].append(dict(market=name, rule=label, bps=bps, lag=lag, slip=slip,
                        confirm=confirm, plans=len(plans), applied=fills, **vals, **info))
                tables["NAV_SETTIMANALI"].extend(
                    dict(market=name, rule=label, bps=bps, lag=lag, slip=slip, confirm=confirm, month=d, nav=n)
                    for d, n in zip(market.days[marks], path[marks, 0], strict=True))
                del book
        print(name, {arm: len(x) for arm, x in rotations.items()}, flush=True)
    for label, rows in tables.items():
        pd.DataFrame(rows).to_csv(args.output / f"{label}.csv", index=False)


if __name__ == "__main__":
    main()
