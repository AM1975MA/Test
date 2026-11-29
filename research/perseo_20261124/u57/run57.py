"""Test the ETF Trader V2 agreement rule on the frozen U44 engine and U50 branches."""

import argparse
from hashlib import file_digest
from io import BytesIO
import json
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
OUT = HERE / "results"
ARCHIVE_SHA = "8b5548d2bc52e9fb95f561c1fd7d0b2251974007537a0f6be31e787f7e3e0baf"
VOTES = ["ORIGINAL_P15_ET", "ORIGINAL_P15_XGB"]
MARKETS = ("USA", "EU", "TR")
KEEP = "U44"
DUAL = "V2_ACCORDO_SU_A"
MARGIN = "SOLO_MARGINE_SU_A"
OPPOSITE = "B_SU_ACCORDO_A"
RULES = (DUAL, MARGIN, OPPOSITE)
EPSILON = 1e-12


def load_votes(archive):
    rows, audit = [], []
    with archive.open("rb") as handle:
        assert file_digest(handle, "sha256").hexdigest() == ARCHIVE_SHA
    with ZipFile(archive) as pack:
        for market in MARKETS:
            for yr in range(2020, 2027):
                root = f"results/fits/{market}_{yr}"
                meta = json.loads(pack.read(f"{root}/DONE.json"))
                if meta.get("unavailable"):
                    continue
                cutoff = pd.Timestamp(meta["cutoff"])
                mature = max(pd.Timestamp(meta[k]["last_grace"]) for k in ("RETURN", "HYBRID"))
                assert mature < cutoff == pd.Timestamp(yr, 1, 1)
                frame = pd.read_pickle(BytesIO(pack.read(f"{root}/PREDICTIONS.pkl")))
                selected = frame.loc[frame.market.eq(market), ["market", "signal_date", "ticker", *VOTES]].copy()
                assert selected.signal_date.dt.year.eq(yr).all()
                assert selected[VOTES].apply(lambda s: s.between(0, 1).all()).all()
                selected["mature"] = mature
                rows.append(selected)
                audit.append(dict(market=market, year=yr, cutoff=cutoff, max_maturity=mature,
                                  rows=len(selected), snapshots=selected.signal_date.nunique()))
    combined = pd.concat(rows, ignore_index=True)
    assert not combined.duplicated(["market", "signal_date", "ticker"]).any()
    books = {(market, date): group.set_index("ticker")[VOTES]
             for (market, date), group in combined.groupby(["market", "signal_date"], sort=False)}
    return books, pd.DataFrame(audit)


def capture_fallback(study, market):
    from combine import source_archive

    archive = source_archive(study.source, market.ctx[0], market.name)
    if archive is None:
        return set()
    return set(archive.groupby("execution_date").passed.any().loc[lambda passed: ~passed].index)


class Stage19:
    def __init__(self, market, marks, lag, votes, fallback, rule):
        self.market = market
        self.votes = votes
        self.fallback = fallback
        self.rule = rule
        self.logs = []
        self.allocations = []
        self.marks = marks
        self.origin = np.searchsorted(marks + lag, np.arange(len(market.days)), side="right") - 1
        self.names = np.array(market.inputs.names)

    def after(self, k, target, gross, state):
        if state["g"] >= 1 or self.origin[k] < 0:
            return target, gross
        original = int(self.marks[self.origin[k]])
        stamp = self.market.days[k]
        a = int(state["i"])
        ids = np.flatnonzero(state["p"] > EPSILON)
        reason = "REVIEW"
        if self.market.days[original] in self.fallback:
            reason = "RIPIEGO_BENCHMARK"
        elif len(ids) != 2 or a not in ids or not self.market.inputs.x.is_risky[ids].all():
            reason = "COPPIA_ASSENTE"
        elif not (target[ids] > EPSILON).all() or gross <= EPSILON or state["pending_reentry"][ids].any():
            reason = "POSIZIONE_BLOCCATA_O_IN_RIENTRO"
        elif not state["obs"][k, ids].all():
            reason = "APERTURA_ASSENTE"
        elif original not in self.market.scores:
            reason = "RANKING_ASSENTE"
        log = dict(day=k, date=stamp, original=self.market.days[original], cap=float(state["g"]),
                   gross_before=float(gross), reason=reason)
        if reason == "REVIEW":
            b, = ids[ids != a]
            known, score, _ = self.market.scores[original]
            assert known < self.market.days[original] <= stamp
            assert abs(target.sum() - 1.) <= EPSILON and abs(target[ids].sum() - 1.) <= EPSILON
            difference = score[a] - score[b]
            a_name, b_name = self.names[[a, b]]
            pair = self.votes.get((self.market.name, known))
            agreement = False
            log.update(a=a_name, b=b_name, known=known, margin=float(difference))
            if not np.isfinite(difference):
                reason = "PUNTEGGIO_ASSENTE"
            elif difference < .03:
                reason = "MARGINE_INSUFFICIENTE"
            elif pair is None or not {a_name, b_name} <= set(pair.index):
                reason = "COMPONENTI_ASSENTI"
            else:
                delta = pair.loc[a_name] - pair.loc[b_name]
                agreement = bool(delta.gt(0).all())
                reason = "ACCORDO" if agreement else "DISACCORDO"
                log.update(et=float(delta[VOTES[0]]), xgb=float(delta[VOTES[1]]))
            log["reason"] = reason
            margin = np.isfinite(difference) and difference >= .03
            if self.rule != KEEP and (agreement or (self.rule == MARGIN and margin)):
                selected = b if self.rule == OPPOSITE else a
                adjusted = np.zeros_like(target)
                adjusted[selected] = target[ids].sum()
                assert np.isclose(adjusted.sum(), target.sum(), atol=EPSILON, rtol=0)
                assert not state["locked"][selected]
                self.allocations.append(dict(log, selected=self.names[selected],
                    old_weight=float(target[selected] * gross), new_weight=float(adjusted[selected] * gross)))
                return adjusted, gross
        if self.rule == KEEP:
            self.logs.append(log)
        return target, gross


def run_accounts(votes, output):
    sys.path.insert(0, str(Path("u47_robustezza").resolve()))
    from core47 import CASES, FrozenCore, Recorder, Study, Table

    study = Study()
    table = Table()
    archived = pd.read_csv("u52_conferma_coppia/results/NAV.csv", parse_dates=["date"], float_precision="round_trip")
    parity = 0
    for name in MARKETS:
        market, fit, activation, marks = study.market(name)
        fallback = capture_fallback(study, market)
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
            observer = FrozenCore(tape)
            key = dict(market=name, bps=bps, lag=lag, slip=slip, confirm=confirm)
            probe = Stage19(market, marks, lag, votes, fallback, KEEP)
            book, info, _ = study.run(market, case, observer, probe)
            base = book["ledger"][:, 0].copy()
            ref = archived.query('market==@name and rule=="U44" and bps==@bps and lag==@lag '
                                 'and slip==@slip and confirm==@confirm')
            np.testing.assert_array_equal(ref.date, market.days)
            np.testing.assert_array_equal(ref.nav, base)
            parity += 1
            table.data["OPPORTUNITA"].extend(dict(key, **row) for row in probe.logs)

            def record(rule, path, measures, changes):
                days = np.array([row["day"] for row in changes], dtype=int)
                stamps = market.days[days]
                episodes = int(bool(len(days))) + int(np.sum(np.diff(days) > 1))
                table.record(market, rule, case, path["ledger"][:, 0], base,
                             dict(measures, exposure=float(path["ledger"][:-1, 12].mean()),
                                  sessions=len(days), months=stamps.to_period("M").nunique(), episodes=episodes,
                                  turnover=float(path["ledger"][:, 4].sum())))

            record(KEEP, book, info, [])
            del book
            for rule in RULES:
                overlay = Stage19(market, marks, lag, votes, fallback, rule)
                book, info, _ = study.run(market, case, observer, overlay)
                logs = overlay.allocations
                first = logs[0]["day"] if logs else len(base) - 1
                np.testing.assert_array_equal(book["ledger"][:first + 1, 0], base[:first + 1])
                record(rule, book, info, logs)
                table.data["INTERVENTI"].extend(dict(key, rule=rule, **row) for row in logs)
                del book
            print(name, case, len(probe.logs), flush=True)
    assert parity == len(MARKETS) * len(CASES)
    for key, rows in table.data.items():
        pd.DataFrame(rows).to_csv(output / f"{key}.csv", index=False)
    (output / "QA_CONTI.json").write_text(json.dumps(dict(reference_parity=parity, status="PASS"), indent=2) + "\n")


def assess_replacements(votes, output):
    raw = pd.read_csv("u50_conferma_intermercato/results/CANDIDATI.csv",
                      parse_dates=["date", "knowledge", "maturity"], float_precision="round_trip")
    assert (raw.knowledge < raw.date).all() and (raw.date < raw.maturity).all()
    assert not raw.duplicated(["market", "date", "asset"]).any()
    scores, candidates = [], []
    for (market, date), group in raw.groupby(["market", "date"]):
        assert group.u44.nunique() == group.knowledge.nunique() == group.maturity.nunique() == 1
        donor = group.u44.iloc[0]
        known = group.knowledge.iloc[0]
        outcomes = group.sort_values("rank").set_index("asset")
        pair = votes.get((market, known))
        rank = dict(market=market, date=date, known=known, donor=donor, maturity=group.maturity.iloc[0],
                    total=len(group), covered=0, consensus=None, native=None)
        if pair is not None and donor in pair.index:
            assets = outcomes.index[outcomes.index.isin(pair.index)]
            rank["covered"] = len(assets)
            if len(assets):
                delta = pair.loc[assets] - pair.loc[donor]
                assert delta.index.equals(assets)
                agreement = delta.gt(0).all(axis=1)
                natives = outcomes.loc[assets]
                rank.update(native=assets[0], native_edge=float(natives.edge.iloc[0]),
                            placebo_edge=float(natives.edge.mean()))
                if agreement.any():
                    winner = agreement.index[agreement][0]
                    rank.update(consensus=winner, consensus_edge=float(natives.loc[winner, "edge"]))
                candidates.extend(dict(market=market, date=date, known=known, asset=k,
                                       rank=int(outcomes.loc[k, "rank"]), et=float(x[VOTES[0]]),
                                       xgb=float(x[VOTES[1]]), agrees=bool(agreement.loc[k]))
                                  for k, x in delta.iterrows())
        scores.append(rank)
    pd.DataFrame(scores).to_csv(output / "SCELTE_B.csv", index=False)
    pd.DataFrame(candidates).to_csv(output / "COMPONENTI_B.csv", index=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--u19", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=OUT)
    args = parser.parse_args()
    out = args.output.resolve()
    out.mkdir(exist_ok=True, parents=True)
    votes, fit = load_votes(args.u19)
    fit.to_csv(out / "FIT_FONTE.csv", index=False)
    assess_replacements(votes, out)
    run_accounts(votes, out)


if __name__ == "__main__":
    main()
