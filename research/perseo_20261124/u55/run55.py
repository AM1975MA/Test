"""Replay frozen U53 versus U44 on the European post-June archive."""

import argparse
from collections import defaultdict
from dataclasses import replace
import json
from pathlib import Path
import sys
from unittest.mock import patch
import warnings
from zipfile import ZipFile

import numpy as np
import pandas as pd

from score55 import BEGIN, END, archive

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "u53"))
import run53 as u53
from core47 import CASES, FrozenCore, Recorder, Study, load_prices
from run45 import known_gate, prepare_market, score_table


def market_tail(study, captures, regenerated, history, end=END, finish_state=None):
    import forward
    from combine import build, source_archive
    from replica import correlations
    from run37 import same_engine

    forward.imports(study.source)
    import ddfirst
    import v6

    zip_names = ("OLC100_20261112_SOURCE_FINAL.zip", "OLC100_CAPTURE_RECHECK_20261112.zip",
                 "OLC100_FORWARD_TOP2_20261112_VERIFICATO.zip")
    paths = [archive(captures, name) for name in zip_names]
    us_old, eu_old = (study.previous.state(market) for market in ("USA", "EU"))
    assert pd.Timestamp(eu_old["dates"][-1]) == BEGIN
    with ZipFile(paths[0]) as bars, ZipFile(paths[1]) as overlap, ZipFile(paths[2]) as rankings:
        usa, us_bridge = forward.price_bridge(us_old, "USA", bars, overlap)
        eu, eu_bridge = forward.price_bridge(eu_old, "EU", bars, overlap)
        forwards = forward.bridge_targets(us_old, usa, forward.score_pairs(rankings, "USA"))
        local_index = forward.bridge_targets(eu_old, eu, forward.score_pairs(rankings, "EU"))
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        warnings.simplefilter("ignore", FutureWarning)
        forward.bridge_risk(us_old, usa, "USA", ddfirst, v6, None)
        forward.bridge_risk(eu_old, eu, "EU", ddfirst, v6, usa)

    days = pd.DatetimeIndex(eu["dates"])
    assert days[-1] == end
    marks = np.flatnonzero(eu["events"])
    assert days[marks[marks >= len(eu_old["dates"])]].equals(
        pd.DatetimeIndex(x["execution"] for x in local_index))
    np.testing.assert_array_equal(days[marks[marks >= len(eu_old["dates"])]].to_numpy(),
                                  pd.to_datetime([x["execution"] for x in forwards]).to_numpy())
    legacy = source_archive(study.source, eu_old, "EU")
    all_proxy = forward.eu_proxy_coverage(eu, usa, study.source / "u20/results/EU_TRANSFER_MAPPING.csv")
    upcoming = all_proxy.loc[all_proxy.forward].copy()
    names = list(eu["tickers"])
    rank = regenerated.sort_values(["signal_date", "rank"])
    groups = rank.groupby("signal_date").ticker.agg(list)
    cut_names = [names[int(eu_old[key][0, -1])] for key in ("d1", "d2")]
    assert groups.loc["2026-06-30"][:2] == cut_names
    causal = {row["execution"]: row for row in local_index}
    edits = []
    for day, pair in upcoming.groupby("execution_date", sort=True):
        execution = days.get_loc(day)
        stamp = causal[day]["signal_date"]
        assert stamp < day and (day - stamp).days <= 7 and stamp in groups.index
        assert (pair.last_data_date < day).all()
        each = pair.sort_values("slot").to_dict("records")
        assert len(each) == 2 and [row["slot"] for row in each] == [0, 1]
        top = groups.loc[stamp][:2]
        current = [row["best_proxy"] if row["passed"] else names[-2 + slot] for slot, row in enumerate(each)]
        # U20 context20.fallback considers the other slot's final candidate before filling each cash sleeve.
        for slot, row in enumerate(each):
            if not row["passed"]:
                local = top[slot]
                if local == current[1 - slot] and top[1 - slot] != local:
                    local = top[1 - slot]
                current[slot] = local
            eu[f"d{slot + 1}"][0, execution:] = names.index(current[slot])
            edits.append(dict(row, ticker=current[slot], local_signal_date=stamp,
                              local_top1=top[0], local_top2=top[1], market="EU"))
    schedules = pd.concat([legacy, pd.DataFrame(edits)], ignore_index=True)
    assert (schedules.groupby("execution_date").size() == 2).all()

    # These two state fields are inherited from U20. The U44 engine trades with mode zero or one.
    close = pd.DataFrame(eu["C"]).where(eu["low_observed"])
    sigma = close.pct_change(fill_method=None).rolling(21, min_periods=15).std().shift(1)
    dyn = (3 * sigma).clip(.03, .10).fillna(.055).to_numpy()
    rebound = ((close > close.rolling(5, min_periods=5).mean()) & (close > close.shift(1))).shift(
        1, fill_value=False).to_numpy()
    n = len(eu_old["dates"])
    for key, extension in (("stop_threshold", dyn), ("rebound", rebound)):
        eu[key] = np.concatenate([eu_old[key], extension[n:]])
    for key in ("d1", "d2", "alt", "weights", "events", "g", "PC", "O", "C"):
        prefix = eu[key][:, :n] if eu_old[key].ndim == 2 and eu_old[key].shape[0] == 1 else eu[key][:n]
        np.testing.assert_array_equal(prefix, eu_old[key])
    if finish_state is None:
        assert (eu["g"][n:] == 1).all()
    else:
        finish_state(eu, v6)

    benchmark = study.previous.BM["EU"]
    target, _, spans, _ = build(eu, "EU", schedules, "STATIC", benchmark)
    signal = same_engine(study.previous, study.stage, eu, "EU", target)
    relation = correlations(eu, spans, study.run27.leg_correlation(eu))
    context = (eu, days, signal, (relation < .70).astype(int), benchmark)
    scores, coverage, marks = score_table("EU", context, history, set())
    market = prepare_market("EU", context, scores, coverage, marks, study.previous, study.replay, study.engine)
    return market, marks, pd.DataFrame(edits), pd.DataFrame(us_bridge + eu_bridge)


class MatchDiagnostics(u53.MarketData):
    """Describe a rejected candidate set without changing the frozen U53 choice."""

    def __init__(self, market, marks):
        super().__init__(market, marks)
        self.explanations = {}
        self.peer_checks = {}

    def options(self, day, stop, donor, eligible, scores):
        result = super().options(day, stop, donor, eligible, scores)
        k = self.offset + day
        group_index = self.group_dates.searchsorted(k + 1, side="right") - 1
        if group_index < 0:
            self.explanations[day] = dict(reason="CLUSTER_NON_DISPONIBILE")
            return result
        group_date = self.group_dates[group_index]
        group = self.groups[group_date]
        if group[donor] < 0:
            self.explanations[day] = dict(reason="TITOLO_SENZA_CLUSTER")
            return result
        peers = np.flatnonzero(eligible & (group == group[donor]))
        history = self.daily[max(0, k - 62):k + 1]
        paired, matched = 0, []
        rows = self.peer_checks[day] = []
        for peer in peers:
            xy = history[:, [donor, peer]]
            keep = np.isfinite(xy).all(axis=1)
            name = self.market.inputs.names[peer]
            rows.append(dict(peer=name, paired_sessions=int(keep.sum()), correlation=None,
                             vol_ratio=None, passes=False))
            if keep.sum() < 40:
                continue
            paired += 1
            move = xy[keep]
            sd = move.std(axis=0)
            if (sd <= 0.).any():
                continue
            ratio = sd[1] / sd[0]
            corr = np.corrcoef(move.T)[0, 1]
            passes = bool(corr >= .70 and 2. / 3. <= ratio <= 1.50)
            rows[-1].update(correlation=corr, vol_ratio=ratio, passes=passes)
            if passes:
                matched.append(name)
        size = int(np.sum(group == group[donor]) - 1)
        ranked = int(np.sum(eligible & np.isfinite(scores)))
        reason = "AMMISSIBILE"
        if result is None:
            if ranked < 2:
                reason = "ROSA_NATIVA_INSUFFICIENTE"
            elif not matched:
                reason = "NESSUN_PEER_AMMISSIBILE"
            else:
                reason = "ROSA_FORZA_RELATIVA_INSUFFICIENTE"
        self.explanations[day] = dict(reason=reason, cluster_peers=size, eligible_peers=len(peers),
                                      peers_with_history=paired, match_count=len(matched),
                                      matches="|".join(matched), ranked_candidates=ranked)
        return result


def matching_data(market, marks):
    history, _ = load_prices("EU")
    q = market.ctx[0]
    n = market.days.searchsorted(BEGIN, side="right")
    cols = [market.inputs.names.index(ticker) for ticker in history.names]
    ext = market.days[n:]
    assert history.dates[-1] == BEGIN and ext[0] > BEGIN
    observed = q["observed"][n:, cols]
    prices = replace(history, dates=history.dates.append(ext),
                     open=np.vstack([history.open, np.where(observed, q["O"][n:, cols], np.nan)]),
                     close=np.vstack([history.close, np.where(observed, q["C"][n:, cols], np.nan)]))
    with patch.object(u53, "load_prices", return_value=(prices, None)):
        return MatchDiagnostics(market, marks)


class HoldoutCapture(u53.Capture):
    def __init__(self, data, lag, observer, start):
        super().__init__(data, lag, observer, True)
        self.start = start

    def before(self, k, target, state):
        if k < self.start:
            return self.observer.before(k, target, state)
        return super().before(k, target, state)

    def after(self, k, target, gross, state):
        if k < self.start:
            return target, gross
        return super().after(k, target, gross, state)


def measurement(market, case, rule, nav, bank, book, info, start, adopted, out):
    key = dict(bps=case[0], lag=case[1], slip=case[2], confirm=case[3], rule=rule)
    view = nav[start:] / nav[start]
    stops = [row for row in bank["kwargs"]["event_log"] if row["signal_index"] >= start]
    broker = [row for row in bank["kwargs"]["broker_log"] if row["index"] >= start]
    orders = [row for row in bank["kwargs"]["order_log"] if row["index"] >= start and row["kind"] == "REENTRY"]
    out["CONTI"].append(dict(key, start=market.days[start], end=market.days[-1], sessions=len(view)-1,
                             ret=view[-1]-1, maxdd=np.min(view / np.maximum.accumulate(view)-1),
                             orders=len(broker), reentries=len(orders), stops=len(stops),
                             fees=sum(row["cost_eur"] for row in broker),
                             exposure=float(book["ledger"][start:-1, 12].mean()), adopted=len(adopted),
                             max_account_error=max(info["cash_error"], info["unit_error"])))
    out["NAV"].extend(dict(key, date=d, nav=v) for d, v in zip(market.days[start:], view))
    for label, seq, index in (("STOP", stops, "signal_index"), ("REENTRY", orders, "index")):
        out["ORDINI_STOP_RIENTRO"].extend(dict(key, event=label, date=market.days[row[index]],
                                               **row) for row in seq)
    return {(row["index"], row["ticker"]) for row in orders}


def matched(study, market, data, tape, nav, bank, capture, case, out):
    names, days = market.inputs.names, market.days
    ident = dict(bps=case[0], lag=case[1], slip=case[2], confirm=case[3])
    for k, e in capture.events.items():
        donor = e.move.donor
        dest = e.options.matched
        for h in u53.HORIZONS:
            terminal = k + h
            mature = terminal < len(days)
            delta = None
            if mature:
                base = u53.episode_branch(study, data, bank, tape, e, donor, terminal)
                np.testing.assert_array_equal(base, nav[k:terminal + 1])
                other = u53.episode_branch(study, data, bank, tape, e, dest, terminal)
                delta = float(np.log(other[-1] / base[-1]))
            out["EVENTI"].append(dict(ident, date=days[k], donor=names[donor], candidate=names[dest],
                                      stop_date=days[e.move.stop], last_close=days[e.last_close],
                                      score_date=e.known, weight=e.weight, corr=e.options.correlation,
                                      vol_ratio=e.options.vol_ratio, weight_until=days[e.move.end],
                                      horizon=h, mature=mature,
                                      maturity=days[terminal] if mature else None, delta_log_nav=delta))


def check_output(out, qa):
    comp = ["bps", "lag", "slip", "confirm"]
    full = pd.DataFrame(out["CONTI"])
    assert len(full) == 2 * len(CASES) and full.max_account_error.max() < 1e-9
    nav = pd.DataFrame(out["NAV"])
    identical = []
    for case, group in nav.groupby(comp):
        pivot = group.pivot(index="date", columns="rule", values="nav")
        assert (pivot.index[0], pivot.index[-1]) == (BEGIN, END)
        assert (pivot.iloc[0] == 1).all() and (pivot > 0).all().all()
        report = full.set_index(comp + ["rule"])
        for rule, path in pivot.items():
            x = report.loc[(*case, rule)]
            np.testing.assert_allclose([x.ret, x.maxdd], [path.iloc[-1] - 1, (path / path.cummax() - 1).min()],
                                       atol=1e-14, rtol=0.)
            assert len(path) == x.sessions + 1
        if report.loc[(*case, "U53"), "adopted"] == 0:
            np.testing.assert_array_equal(pivot.U44, pivot.U53)
            identical.append([int(value) for value in case])
    qa.update(accounts=len(full), identical_without_intervention=identical,
              distinct_reentry_dates=len({x["date"] for x in out["OPPORTUNITA"]}),
              completed_event_horizons=sum(row["mature"] for row in out["EVENTI"]),
              maximum_account_error=float(full.max_account_error.max()))


def replay(study, market, marks, output):
    data = matching_data(market, marks)
    start = market.days.get_loc(BEGIN)
    tapes = {}
    veto_audit = []
    for case in CASES[:2]:
        recorder = Recorder(market, market.fit, market.activation)
        book, _, _ = study.run(market, case, recorder)
        tapes[case[0]] = recorder.tape
        veto_audit.extend(dict(bps=case[0], **x) for x in recorder.layer.logs if x["date"] >= BEGIN)
        del book
    outputs = defaultdict(list)
    verified = pd.read_csv("u52_conferma_coppia/results/NAV.csv", parse_dates=["date"], float_precision="round_trip")
    qa = dict(prefix_checks=0, causal_pair_checks=0, baseline_opening_match=True,
              start_nav_from_U52={}, forward_fit_last_maturity=None)
    for case in CASES:
        bps, lag, slip, confirm = case
        tape = tapes[bps]
        if lag:
            tape = np.vstack((tape[:1], tape[:-1]))
        frozen = FrozenCore(tape)
        data.explanations.clear()
        data.peer_checks.clear()
        capture = HoldoutCapture(data, confirm, frozen, start)
        reference, info, bank = study.run(market, case, capture, capture, save=True)
        control = reference["ledger"][:, 0]
        prior = verified.query('market == "EU" and rule == "U44" and bps == @bps and lag == @lag '
                               'and slip == @slip and confirm == @confirm')
        np.testing.assert_array_equal(prior.date, market.days[:start + 1])
        np.testing.assert_array_equal(prior.nav, control[:start + 1])
        qa["prefix_checks"] += 1
        qa["start_nav_from_U52"][str(case)] = float(control[start])
        orders = measurement(market, case, "U44", control, bank, reference, info, start, {}, outputs)
        stops = {(row["signal_index"], row["ticker"]) for row in bank["kwargs"]["event_log"]}
        matched(study, market, data, tape, control, bank, capture, case, outputs)
        qa["causal_pair_checks"] += u53.audit_inputs(data, capture.events)
        plans = {k: replace(e.move, destination=e.options.matched) for k, e in capture.events.items()}
        layer = u53.Apply(plans, data)
        variant, info, variant_bank = study.run(market, case, frozen, layer, save=True)
        changed = variant["ledger"][:, 0]
        np.testing.assert_array_equal(changed[:min(plans, default=len(control)-1) + 1],
                                      control[:min(plans, default=len(control)-1) + 1])
        measurement(market, case, "U53", changed, variant_bank, variant, info, start, layer.adopted, outputs)
        counts = defaultdict(int)
        for k, row in capture.opportunities.items():
            names, days = market.inputs.names, market.days
            donor = names[row["donor"]]
            assert (k, donor) in orders and (row["stop"], donor) in stops
            p = plans.get(k)
            status = row["status"]
            counts[status] += 1
            diagnostics = data.explanations.get(k - 1 - confirm, dict(reason="RANKING_ASSENTE_O_SCADUTO"))
            outputs["OPPORTUNITA"].append(dict(bps=bps, lag=lag, slip=slip, confirm=confirm, date=days[k],
                donor=donor, stop=days[row["stop"]], status=status, candidate=names[p.destination] if p else None,
                applied=k in layer.adopted, **diagnostics))
            outputs["PEER"].extend(dict(bps=bps, lag=lag, slip=slip, confirm=confirm, date=days[k], donor=donor,
                                        **entry) for entry in data.peer_checks.get(k - 1 - confirm, ()))
        print(case, "returns", len(orders), "coverage", dict(counts), "applied", len(layer.adopted), flush=True)

    fits = pd.DataFrame(market.fit.audits)
    assert fits.cutoff.le(BEGIN).all() and (fits.last_maturity < fits.cutoff).all()
    qa["forward_fit_last_maturity"] = str(fits.loc[fits.cutoff.eq(BEGIN), "last_maturity"].max().date())
    check_output(outputs, qa)
    schemas = {
        "EVENTI": ["bps","lag","slip","confirm","date","donor","candidate","stop_date","last_close","score_date",
                   "weight","corr","vol_ratio","weight_until","horizon","mature","maturity","delta_log_nav"],
        "OPPORTUNITA": ["bps","lag","slip","confirm","date","donor","stop","status","candidate","applied",
                       "reason","cluster_peers","eligible_peers","peers_with_history","match_count","matches",
                       "ranked_candidates"],
        "PEER": ["bps","lag","slip","confirm","date","donor","peer","paired_sessions","correlation","vol_ratio",
                 "passes"],
    }
    for name in ("CONTI", "NAV", "ORDINI_STOP_RIENTRO", *schemas):
        pd.DataFrame(outputs[name], columns=schemas.get(name)).to_csv(output / f"{name}.csv", index=False)
    pd.DataFrame(veto_audit, columns=["bps","date","action","ticker","original","rank"]).to_csv(
        output / "VETO_U44.csv", index=False)
    pd.DataFrame(market.coverage).loc[lambda df: df.date.ge(BEGIN)].to_csv(
        output / "COPERTURA_RANKING_U44.csv", index=False)
    (output / "QA_REPLAY.json").write_text(json.dumps(dict(qa, status="PASS"), indent=2) + "\n")


def main():
    args = argparse.ArgumentParser()
    args.add_argument("--inputs", type=Path, required=True)
    args.add_argument("--output", type=Path, default=HERE / "results")
    opts = args.parse_args()
    rank_qa = json.loads((opts.output / "QA_RANKING.json").read_text())
    assert rank_qa["status"] == "PASS" and rank_qa["june_full_rank_match"]
    study = Study()
    new = pd.read_csv(opts.output / "SCORES_LOCAL_EU.csv", parse_dates=["signal_date"], float_precision="round_trip")
    history = pd.concat([study.local, new.loc[new.signal_date.ge(BEGIN), study.local.columns]], ignore_index=True)
    assert not history.duplicated(["market", "signal_date", "ticker"]).any()
    mkt, marks, mapping, bridge = market_tail(study, opts.inputs / "captures", new, history)
    mapping.to_csv(opts.output / "MAPPING_U20.csv", index=False)
    bridge.to_csv(opts.output / "CONTROLLI_RACCORDO.csv", index=False)
    from core47 import Predictor
    mkt.fit = Predictor(mkt.items, mkt.truth)
    mkt.activation = next(k for k in mkt.items if known_gate(mkt.fit, mkt.days[k]))
    replay(study, mkt, marks, opts.output)


if __name__ == "__main__":
    main()
