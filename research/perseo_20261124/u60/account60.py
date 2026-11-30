"""Replay the two slots separately, with identical forecasts in the stop ablation."""
import argparse
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(Path(p).resolve()) for p in ("u47_robustezza", "u51_ranking_integrale")]
from core47 import CASES, FrozenCore, Recorder, Study
from run51 import RankedCore, Rotation
from run46 import statistics


def inputs(out, name):
    dating = ["date", "end", "known"]
    roster = pd.read_csv(out / "TOP10.csv", parse_dates=dating).query("market == @name and period == 'STORIA'")
    pairs = pd.read_csv(out / "COPPIE.csv", parse_dates=dating).query(
        "market == @name and period == 'STORIA' and lag == 0")
    # Only pre-open columns are accessible to the selector.
    known_pairs = pairs[["date", "hi", "lo", "direction", "score_gap", "rank_gap"]]
    return {d: (g.end.iloc[0], set(g.ticker)) for d, g in roster.groupby("date")}, {
        d: g for d, g in known_pairs.groupby("date")}


class Capture(Recorder):
    def __init__(self, market, fit, activation, roster, pairs):
        super().__init__(market, fit, activation)
        self.roster, self.pairs = roster, pairs
        self.plans = {"A": {}, "B": {}}
        self.audit = []
        self.name_index = {name: i for i, name in enumerate(self.inputs.names)}

    def before(self, k, target, held):
        base = super().before(k, target, held)
        date = self.inputs.dates[k]
        if date not in self.roster or not held["e"][k]:
            return base
        end, names = self.roster[date]
        active = np.flatnonzero(base > 1e-12)
        primary = int(held["q"]["d1"][0, k])
        valid = self.inputs.x.is_risky & (held["lock_until"] < k) & held["controller"].release
        roles_ok = len(active) == 2 and primary in active and valid[active].all()
        for role in self.plans:
            row = dict(date=date, end=end, role=role, status="PIANO_NON_A_DUE_AMMISSIBILI")
            self.audit.append(row)
            if not roles_ok:
                continue
            secondary = int(active[active != primary][0])
            donor, other = (primary, secondary) if role == "A" else (secondary, primary)
            old = self.inputs.names[donor]
            row.update(old=old, other=self.inputs.names[other], donor_weight=base[donor],
                       other_weight=base[other], status="TITOLARE_FUORI_TOP10")
            if old not in names:
                continue
            row["status"] = "NESSUNO_SFIDANTE_COMPARABILE"
            if date not in self.pairs:
                continue
            candidates = []
            for pair in self.pairs[date].itertuples():
                if old not in (pair.hi, pair.lo):
                    continue
                rival = pair.lo if old == pair.hi else pair.hi
                idx = self.name_index[rival]
                if idx == other or not valid[idx]:
                    continue
                prefer_rival = (old == pair.hi and pair.direction < 0) or (old == pair.lo and pair.direction > 0)
                candidates.append((pair.score_gap, pair.rank_gap, rival, prefer_rival, pair.direction == 0))
            if candidates:
                _, _, rival, switch, tie = min(candidates)
                row.update(challenger=rival, status="CAMBIO" if switch else "PARI" if tie else "CONFERMA",
                           eligible=len(candidates))
                if switch:
                    self.plans[role][k] = Rotation(self.inputs.dates.get_loc(end),
                                                  ((donor, self.name_index[rival]),))
        return base


def account(study, market, name, out):
    geo, fit, activation, _ = market
    roster, pairs = inputs(out, name)
    captures = {}
    rows, navs, slots = [], [], []
    for case in CASES[:2]:
        capture = Capture(geo, fit, activation, roster, pairs)
        book, _, _ = study.run(geo, case, capture)
        study.check(geo, case, book["ledger"][:, 0], False)
        captures[case[0]] = capture
        slots.extend(dict(market=name, bps=case[0], **record) for record in capture.audit)
        del book
    ref = pd.read_csv(HERE.parent / "u57/results/NAV.csv", parse_dates=["date"], float_precision="round_trip")
    ref = ref[ref.market.eq(name) & ref.rule.eq("U44")]
    for case in CASES:
        bps, lag, slip, confirm = case
        capture = captures[bps]
        tape = capture.tape if lag == 0 else np.vstack([capture.tape[:1], capture.tape[:-1]])
        target = ref.query("bps==@bps and lag==@lag and slip==@slip and confirm==@confirm")
        np.testing.assert_array_equal(target.date, geo.days)
        layers = (["SOLO_TARGET_LORDO", "RISCHIO_LORDO", "SENZA_STOP", "U44_COMPLETO"]
                  if case == CASES[0] else ["U44_COMPLETO"])
        for layer in layers:
            original = study.engine
            def run_engine(*args, **kwargs):
                if layer != "U44_COMPLETO":
                    kwargs["fast_stop"] = False
                if layer in ("SOLO_TARGET_LORDO", "RISCHIO_LORDO"):
                    kwargs["broker"] = dict(kwargs["broker"], ticket=0., impact=0.)
                if layer == "SOLO_TARGET_LORDO":
                    kwargs["risk_on"] = False
                return original(*args, **kwargs)
            for role in ("U44", "A", "B"):
                plans = capture.plans.get(role, {})
                obs = FrozenCore(tape) if role == "U44" else RankedCore(tape, plans, lag)
                with patch.object(study, "engine", run_engine):
                    book, info, _ = study.run(geo, case, obs)
                nav = book["ledger"][:, 0]
                if layer in ("SOLO_TARGET_LORDO", "RISCHIO_LORDO"):
                    assert info["fees"] == 0
                if layer != "U44_COMPLETO":
                    assert info["stop_count"] == info["signal_releases"] == info["timed_releases"] == 0
                if role == "U44":
                    base = nav.copy()
                    if layer == "U44_COMPLETO":
                        np.testing.assert_array_equal(base, target.nav)
                else:
                    first = min(plans, default=len(base)-1) + lag
                    np.testing.assert_array_equal(nav[:first+1], base[:first+1])
                metric = statistics(geo.days, nav)
                ref_metric = statistics(geo.days, base)
                meta = dict(market=name, bps=bps, lag=lag, slip=slip, confirm=confirm, layer=layer, role=role)
                rows.append(dict(meta, **metric, delta_cagr=metric["cagr"]-ref_metric["cagr"],
                                 delta_dd=metric["maxdd"]-ref_metric["maxdd"], plans=len(plans),
                                 adopted=0 if role=="U44" else obs.adopted(book), **info))
                navs.append(pd.DataFrame(dict(meta, date=geo.days, nav=nav.copy())))
                del book
        print(name, case, "reconciled", flush=True)
    for label, frame in [("CONTI", pd.DataFrame(rows)), ("NAV", pd.concat(navs)), ("SLOT", pd.DataFrame(slots))]:
        frame.to_csv(out / f"{label}_{name}.csv.gz", index=False, compression={"method": "gzip", "mtime": 0})


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("market", choices=["USA", "EU", "TR"])
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    engine = Study()
    account(engine, engine.market(opt.market), opt.market, opt.out)
