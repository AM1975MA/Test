"""Compare the first ETF and both ETF slots on the verified U44 account."""

from dataclasses import dataclass
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

sys.path[:0] = [str(Path(p).resolve()) for p in ("u47_robustezza", "u48_ranking")]
from core47 import CASES, GEO, Recorder, Study, Table, load_prices
from history51 import CLUSTER, NATIVE, RULES, TICKER, ConditionedHistory, causal_audit, order, scores
from run48 import pair_accuracy


OUT = Path(__file__).resolve().parent / "results"
SINGLES = {rule: (f"{rule}_SOLO_A", f"{rule}_SOLO_B") for rule in RULES}
REPLAYS = (*RULES, *(arm for slots in SINGLES.values() for arm in slots))


@dataclass(frozen=True)
class Rotation:
    end: int
    transfers: tuple[tuple[int, int], ...]


def rotation(end, held, selected):
    donors = [a for a in held if a not in selected]
    rivals = [a for a in selected if a not in held]
    assert len(donors) == len(rivals) and len(set(selected)) == len(held) == 2
    return Rotation(end, tuple(zip(donors, rivals)))


class Capture(Recorder):
    def __init__(self, market, fit, activation, schedule):
        super().__init__(market, fit, activation)
        self.schedule = schedule
        self.plans = {rule: {} for rule in REPLAYS}
        self.events = []

    def before(self, k, target, held):
        selected = super().before(k, target, held)
        if k not in self.schedule or not held["e"][k]:
            return selected
        end, ranking, known = self.schedule[k]
        primary = int(held["q"]["d1"][0, k])
        slots = np.flatnonzero(selected > 1e-12)
        valid = self.inputs.x.is_risky & (held["lock_until"] < k) & held["controller"].release
        if len(slots) != 2 or primary not in slots or not valid[slots].all():
            return selected
        core = (primary, int(slots[slots != primary][0]))
        eligible = {rule: tuple(int(j) for j in ranking[rule] if valid[j]) for rule in RULES}
        assert all(set(c) == set(eligible[NATIVE]) for c in eligible.values())
        if len(eligible[NATIVE]) < 2:
            return selected
        choices = {rule: values[:2] for rule, values in eligible.items()}
        for rule, (first, second) in SINGLES.items():
            ranked = eligible[rule]
            choices[first] = (next(j for j in ranked if j != core[1]), core[1])
            choices[second] = (core[0], next(j for j in ranked if j != core[0]))
        names = self.inputs.names
        for rule, pair in choices.items():
            change = rotation(end, core, pair)
            if change.transfers:
                self.plans[rule][k] = change
            destinations = dict(change.transfers)
            self.events.append(dict(date=self.inputs.dates[k], known=known, rule=rule, a=names[core[0]],
                b=names[core[1]], chosen_a=names[destinations.get(core[0], core[0])],
                chosen_b=names[destinations.get(core[1], core[1])], changed_a=core[0] in destinations,
                changed_b=core[1] in destinations, eligible=len(eligible[NATIVE])))
        return selected


class RankedCore:
    def __init__(self, tape, plans, lag):
        self.tape = tape
        self.plans = {k + lag: Rotation(r.end + lag, r.transfers) for k, r in plans.items()}
        self.active = None
        self.attempts = set()

    def before(self, k, target, held):
        base = self.tape[k].copy()
        if k in self.plans:
            self.active = k, self.plans[k]
        if self.active is None:
            return base
        origin, rotation = self.active
        if k >= rotation.end:
            self.active = None
            return base
        replaced = [a for a, _ in rotation.transfers]
        bought = [b for _, b in rotation.transfers]
        weights = base[replaced].copy()
        if not (weights > 1e-12).all() or (base[bought] > 1e-12).any():
            return base
        base[replaced] = 0.
        base[bought] = weights
        assert np.isclose(base.sum(), self.tape[k].sum(), rtol=0., atol=1e-13)
        self.attempts.add(origin)
        return base

    def adopted(self, book):
        units = book["primary_units"]
        return sum(np.any((units[k:min(r.end, len(units)-1), [j for _, j in r.transfers]] > 1e-12).all(axis=1))
                   for k, r in self.plans.items())


def quality(raw, selected, outcome):
    idx = order(selected)[:2]
    pair = outcome[idx]
    observable = np.isfinite(outcome)
    realized = outcome[observable]
    ranking = selected[observable]
    best = np.sort(realized)[-2:]
    spearman = (np.corrcoef(rankdata(ranking), rankdata(realized))[0, 1]
                if np.unique(ranking).size > 1 and np.unique(realized).size > 1 else np.nan)
    return dict(first=raw[idx[0]], second=raw[idx[1]], first_return=pair[0],
        pair_return=np.log(np.exp(pair).mean()), available=int(np.isfinite(pair).sum()),
        oracle_first=best[-1] if len(best) else np.nan,
        oracle_pair=np.log(np.exp(best).mean()) if len(best) == 2 else np.nan,
        spearman=spearman, concordance=pair_accuracy(ranking, realized), measured=int(observable.sum()))


def evaluate(market, bank, marks, output):
    raw = bank.raw
    calendar = raw.dates.get_indexer(market.days)
    assert (calendar >= 0).all()
    names = np.array(market.inputs.names)
    lookup = {n: j for j, n in enumerate(names)}
    translation = np.array([lookup[n] for n in raw.names])
    schedule = {}
    for k, end in zip(marks[:-1], marks[1:]):
        day = market.days[k]
        before = calendar[k]
        detail = dict(market=market.name, date=day, status="NO_RANK_OR_FRAME")
        output.data["COPERTURA"].append(detail)
        if k not in market.scores or before not in bank.frames:
            continue
        frame = bank.frames[before]
        known, native, _ = market.scores[k]
        values = native[translation[frame.asset]]
        eligible = np.flatnonzero(np.isfinite(values) & market.inputs.x.is_risky[translation[frame.asset]])
        ids = frame.asset[eligible[order(values[eligible])[:10]]]
        detail["nomi"] = len(ids)
        if len(ids) < 2:
            detail["status"] = "ROSA_CORTA"
            continue
        prediction = bank.predict(before, ids)
        if prediction is None:
            detail["status"] = "WARMUP"
            continue
        estimate, months, stamp = prediction
        assert max(stamp, known) < day
        rn = scores(native[translation[ids]], estimate)
        schedule[k] = end, {rule: translation[ids[order(v)]] for rule, v in rn.items()}, known
        detail["status"] = "PREVISTO"
        outcome = bank.outcome(before, calendar[end])[ids]
        meta = dict(market=market.name, date=day, rank_known=known, cutoff=raw.dates[before-1],
                    trained_through=stamp, maturity=market.days[end], months=months)
        for rule, v in rn.items():
            output.data["QUALITA"].append(dict(**meta, rule=rule, **quality(raw.names[ids], v, outcome)))
        for j, index in enumerate(ids):
            output.data["PREVISIONI"].append(dict(**meta, ticker=raw.names[index], observed=outcome[j],
                native=rn[NATIVE][j], cluster_rank=rn[CLUSTER][j], ticker_rank=rn[TICKER][j],
                peer_expectation=estimate[j, 0], ticker_expectation=estimate[j, 1],
                ticker_months=int(estimate[j, 2]), ticker_weight=estimate[j, 3],
                peers=int(estimate[j, 4]), peer_weight=estimate[j, 5]))
    return schedule


def main():
    study = Study()
    table = Table()
    audits = {}
    for name in GEO:
        market, fit, activation, marks = study.market(name)
        raw, _ = load_prices(name)
        history = ConditionedHistory(raw)
        audits[name] = causal_audit(history)
        schedule = evaluate(market, history, marks, table)
        captures = {}
        for case in CASES[:2]:
            bps = case[0]
            observer = Capture(market, fit, activation, schedule)
            book, _, _ = study.run(market, case, observer)
            nav = book["ledger"][:, 0].copy()
            study.check(market, case, nav, False)
            captures[bps] = observer, nav
            table.data["SCELTE"].extend(dict(market=name, bps=bps, **row) for row in observer.events)
            del book
        for case in CASES:
            bps, lag, *_ = case
            capture, original = captures[bps]
            tape = capture.tape
            if lag:
                tape = np.vstack((tape[:1], tape[:-1]))
            base_core = RankedCore(tape, {}, lag)
            book, details, _ = study.run(market, case, base_core)
            base = book["ledger"][:, 0].copy()
            if not lag:
                np.testing.assert_array_equal(base, original)
            table.record(market, "U44", case, base, base, details)
            del book
            for rule in REPLAYS:
                plan = capture.plans[rule]
                core = RankedCore(tape, plan, lag)
                book, details, _ = study.run(market, case, core)
                table.record(market, rule, case, book["ledger"][:, 0], base,
                             dict(details, plans=len(plan), attempted=len(core.attempts), adopted=core.adopted(book)))
                del book
        print(name, len(schedule), "date previste", {r: len(p) for r, p in captures[15][0].plans.items()}, flush=True)
    OUT.mkdir(exist_ok=True)
    for name, rows in table.data.items():
        pd.DataFrame(rows).to_csv(OUT / f"{name}.csv", index=False)
    (OUT / "QA_CAUSALE.json").write_text(json.dumps(audits, default=str, indent=2) + "\n")


if __name__ == "__main__":
    main()
