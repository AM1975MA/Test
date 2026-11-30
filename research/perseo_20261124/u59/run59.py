"""Replay the fixed U58 review on the original TR1846 catalogue after July."""

import argparse
from collections import defaultdict
from dataclasses import replace
import inspect
import json
from pathlib import Path
import sys
from unittest.mock import patch
import warnings
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(Path("u47_robustezza").resolve()), str(HERE.parent / "u58"),
                str(HERE.parent / "u51"), str(HERE.parent / "u56")]
from core47 import CASES, FrozenCore, Predictor, Recorder, Study, load_prices
from run45 import known_gate, prepare_market, score_table
from rank59 import BEGIN, END
from run58 import outcome
from run51 import Capture, Table, evaluate
from history51 import ConditionedHistory
import weekly58


def append_bars(old, tail):
    names = list(old["tickers"])
    assert names[-2:] == ["EUR_CASH_A", "EUR_CASH_B"]
    np.testing.assert_array_equal(names[:-2], tail["names"])
    dated = pd.DatetimeIndex(old["dates"])
    forward = pd.DatetimeIndex(tail["dates"])
    assert dated[-1] == BEGIN < forward[0] and forward[-1] == END
    new = dict(old, dates=dated.append(forward).to_numpy())
    for label, mask in (("observed", "open_observed"), ("low_observed", "observed")):
        additional = np.column_stack([tail[mask], np.ones((len(forward), 2), bool)])
        new[label] = np.vstack([old[label], additional])
    for key in ("O", "C", "L"):
        extra = np.column_stack([tail[key], np.ones((len(forward), 2))])
        carry = pd.DataFrame(np.vstack([old[key][-1], extra])).ffill().to_numpy()[1:]
        new[key] = np.vstack([old[key], carry])
    return new


def read_sources(study, base, tail, scores, paths, u19):
    from combine import source_archive, build
    from replica import correlations
    from run37 import same_engine
    import forward
    import replay56

    ddfirst, v6, *_ = forward.imports(study.source)
    loc = append_bars(base, tail)
    us = study.previous.state("USA")
    with ZipFile(paths["bars"]) as bars, ZipFile(paths["overlap"]) as overlap, ZipFile(paths["pairs"]) as pairs:
        usa, _ = forward.price_bridge(us, "USA", bars, overlap)
        us_marks = forward.bridge_targets(us, usa, forward.score_pairs(pairs, "USA"))
        us_starts = pd.DatetimeIndex(x["execution"] for x in us_marks)
    days = pd.DatetimeIndex(loc["dates"])
    assert pd.Timestamp(usa["dates"][-1]) < days[-1] and days[-1] == END
    known = scores.loc[scores.signal_date.ge(BEGIN)].sort_values(["signal_date", "rank"])
    top = (known.groupby("signal_date").ticker.agg(list).apply(lambda picks: picks[:2])
           .rename("ticker_pair").reset_index())
    top[["ticker1", "ticker2"]] = pd.DataFrame(top.ticker_pair.tolist(), index=top.index)
    schedule = forward.bridge_targets(base, loc, top)
    local_days = pd.DatetimeIndex(x["execution"] for x in schedule)
    assert local_days.equals(us_starts)
    by_exec = {x["execution"]: x for x in schedule}
    legacy = source_archive(study.source, base, "TR")
    assert legacy.best_proxy.dropna().isin(study.eligible).all()
    assert set(loc["tickers"][:-2]) == study.eligible

    # Reuse the U55 bridge for the same U20 transfer equation and its historical parity audit.
    transfer_src = inspect.getsource(forward.eu_proxy_coverage)
    assert transfer_src.count('"SXR8.DE"') == 1
    scope = dict(forward.__dict__)
    exec(compile(transfer_src.replace('"SXR8.DE"', '"IE00B5BMR087"'),
                 "<U20 transfer on TR1846 benchmark>", "exec"), scope)
    mapped = scope["eu_proxy_coverage"](loc, usa, study.source / "u20/results/TR_TRANSFER_MAPPING.csv")
    rows = []
    for day, entries in mapped.loc[mapped.forward].groupby("execution_date"):
        k = days.get_loc(day)
        event = by_exec[day]
        names = list(loc["tickers"])
        fallbacks = [event["ticker1"], event["ticker2"]]
        pair = entries.sort_values("slot").to_dict("records")
        assert len(pair) == 2 and [p["slot"] for p in pair] == [0, 1]
        picked = [row["best_proxy"] if row["passed"] else names[-2 + j] for j, row in enumerate(pair)]
        for j, row in enumerate(pair):
            if not row["passed"]:
                candidate = fallbacks[j]
                if candidate == picked[1 - j] and fallbacks[1 - j] != candidate:
                    candidate = fallbacks[1 - j]
                picked[j] = candidate
            loc[f"d{j + 1}"][0, k:] = names.index(picked[j])
            rows.append(dict(row, ticker=picked[j], local_signal_date=event["signal_date"],
                             local_top1=fallbacks[0], local_top2=fallbacks[1], market="TR"))
    assert set(local_days) == {row["execution_date"] for row in rows}
    transfers = pd.concat([legacy, pd.DataFrame(rows)], ignore_index=True)

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        warnings.simplefilter("ignore", FutureWarning)
        forward.bridge_risk(base, loc, "TR", ddfirst, v6, usa)
        port, = (u19 / "sources").rglob("V6_PORT_SOURCE.py")
        # The TR risk is also aligned to the latest completed US session.
        with patch.object(replay56, "CUTOFF", BEGIN):
            risk = replay56.finish_v6(loc, usa, v6, port)
    n = len(base["dates"])
    prices = pd.DataFrame(loc["C"]).where(loc["low_observed"])
    vol = prices.pct_change(fill_method=None).rolling(21, min_periods=15).std().shift(1)
    stop = (3 * vol).clip(.03, .10).fillna(.055).to_numpy()
    rebound = ((prices > prices.rolling(5, min_periods=5).mean()) & (prices > prices.shift(1))).shift(
        1, fill_value=False).to_numpy()
    for key, extra in (("stop_threshold", stop), ("rebound", rebound)):
        loc[key] = np.concatenate([base[key], extra[n:]])
    for name, old in base.items():
        if name == "tickers":
            np.testing.assert_array_equal(loc[name], old)
        elif old.shape[0] == n:
            np.testing.assert_array_equal(loc[name][:n], old, err_msg=name)
        elif old.ndim >= 2 and old.shape[1] == n:
            np.testing.assert_array_equal(loc[name][:, :n], old, err_msg=name)

    bm = study.previous.BM["TR"]
    target, _, spans, _ = build(loc, "TR", transfers, "STATIC", bm)
    signal = same_engine(study.previous, study.stage, loc, "TR", target)
    relation = correlations(loc, spans, study.run27.leg_correlation(loc))
    context = (loc, days, signal, (relation < .70).astype(int), bm)
    history = pd.concat([study.local, scores.loc[scores.signal_date.ge(BEGIN), study.local.columns]],
                        ignore_index=True)
    ranking, trace, marks = score_table("TR", context, history, study.eligible)
    market = prepare_market("TR", context, ranking, trace, marks, study.previous, study.replay, study.engine)
    fit = Predictor(market.items, market.truth)
    activation = next(k for k in market.items if known_gate(fit, market.days[k]))
    return market, fit, activation, marks, pd.DataFrame(rows), risk


def raw_prices(tail):
    history, _ = load_prices("TR")
    np.testing.assert_array_equal(history.names, tail["names"])
    assert history.dates[-1] == BEGIN
    return replace(history, dates=history.dates.append(pd.DatetimeIndex(tail["dates"])),
                   open=np.vstack([history.open, tail["O"]]), close=np.vstack([history.close, tail["C"]]))


def plan(study, market, fit, activation, marks, raw, out):
    rows = Table()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        bank = ConditionedHistory(raw)
        queue = evaluate(market, bank, marks, rows)
    observed = Capture(market, fit, activation, queue)
    nominal, _, _ = study.run(market, CASES[0], observed)
    del nominal
    full = pd.DataFrame(observed.events).query('rule == "NATIVO"')
    full_rank = pd.DataFrame(rows.data["PREVISIONI"])
    used = ["date", "rank_known", "ticker", "native"]
    previous = pd.read_csv("u51_ranking_integrale/results/SCELTE.csv", parse_dates=["date", "known"]).query(
        'market=="TR" and rule=="NATIVO" and bps==15')
    old = full[full.date.lt(BEGIN)]
    cols = ["date", "known", "a", "b", "eligible"]
    pd.testing.assert_frame_equal(old[cols].reset_index(drop=True), previous[cols].reset_index(drop=True))
    with patch.object(weekly58, "load_prices", return_value=(raw, None)):
        rotations, checks = weekly58.leader(market, marks, full, full_rank[used])

    # Reproduce the historical fixed dates and chosen ISINs before accepting the extension.
    historic = pd.read_csv(HERE.parent / "u58/results/CONTROLLI_SETTIMANALI.csv", parse_dates=["month", "review"])
    historic = historic.query('market == "TR" and fixed')
    weekly = pd.DataFrame(checks)
    fixed = weekly.query("fixed")
    new_fixed = fixed.loc[fixed.month.ge(BEGIN)].copy()
    for row in new_fixed.itertuples():
        known = weekly.loc[weekly.month.eq(row.month) & weekly.review.le(row.review)]
        assert known.spread.notna().sum() >= 2, "A fixed review cannot require post-order cluster coverage"
    pre = fixed.loc[fixed.month.lt(BEGIN), ["month", "review", "a", "b", "challenger"]]
    benchmark = historic[pre.columns]
    pd.testing.assert_frame_equal(pre.reset_index(drop=True), benchmark.reset_index(drop=True))
    assert (fixed.known < fixed.month).all() and (fixed.last_close < fixed.review).all()
    chosen = full.loc[full.date.ge(BEGIN)].copy()
    chosen.to_csv(out / "COPPIE_U44_PER_U58.csv", index=False)
    new_fixed.to_csv(out / "PIANI_CALENDARIO.csv", index=False)
    coverage = pd.DataFrame(rows.data["COPERTURA"]).query('date >= @BEGIN').copy()
    last = market.days[marks[-1]]
    coverage.loc[len(coverage) + len(rows.data["COPERTURA"])] = dict(market="TR", date=last,
                                                                  status="CICLO_INCOMPLETO")
    coverage["targets_u44"] = [
        "|".join(sorted(market.inputs.names[i] for i in np.flatnonzero(
            observed.tape[market.days.get_loc(d)] > 1e-12))) for d in coverage.date
    ]
    coverage["fixed_review"] = coverage.date.map(new_fixed.set_index("month").review)
    coverage.to_csv(out / "COPERTURA_U51.csv", index=False)
    planned = {k: r for k, r in rotations[weekly58.ALL].items() if market.days[k] >= BEGIN}
    return planned, observed.tape, len(pre)


def compare(study, market, fit, activation, marks, planned, first_tape, out):
    days = market.days
    start = days.get_loc(BEGIN)
    stop = len(days) - 1
    settlement = marks[marks >= start]
    qa = {}
    archive = pd.read_csv(HERE.parent / "u57/results/NAV.csv", parse_dates=["date"],
                          float_precision="round_trip")
    archive = archive.query('market == "TR" and rule == "U44"')
    recorder = Recorder(market, fit, activation)
    book, _, _ = study.run(market, CASES[1], recorder)
    del book
    data = defaultdict(list)
    for bps, lag, slip, confirm in CASES:
        case = (bps, lag, slip, confirm)
        tape = first_tape if bps == 15 else recorder.tape
        if lag:
            tape = np.vstack((tape[:1], tape[:-1]))
        trace = archive.query('bps==@bps and lag==@lag and slip==@slip and confirm==@confirm')
        np.testing.assert_array_equal(trace.date, days[:start + 1])
        baseline, _, _ = study.run(market, case, FrozenCore(tape))
        historical_count = len(trace)
        np.testing.assert_array_equal(baseline["ledger"][:start+1, 0], trace.nav)
        anchor = float(baseline["ledger"][start, 0])
        del baseline
        qa[str(case)] = dict(exact_archived_marks=historical_count, nav_on_first_open=anchor)
        terminal = [("TUTTO", start, stop), ("CICLI_CONCLUSI", start, int(settlement[-1] + lag))]
        monthly = [(str(days[a].to_period("M")), int(a), int(b)) for a, b in zip(
            settlement + lag, np.r_[settlement[1:] + lag, stop])]
        for name, observer in (("U44", FrozenCore(tape)), (weekly58.ALL, weekly58.Switch(tape, planned, lag))):
            book, info, saved = study.run(market, case, observer, save=True)
            path = book["ledger"]
            np.testing.assert_array_equal(path[:start + 1, 0], trace.nav)
            admitted = observer.admitted if name != "U44" else set()
            broker = saved["kwargs"]["broker_log"]
            stops = saved["kwargs"]["event_log"]
            buys = {(r["index"], r["ticker"]) for r in broker
                    if r["kind"] == "REBALANCE" and r["signed_notional_eur"] > 0}
            stopped = {(r["signal_index"], r["ticker"]) for r in stops}
            purchased, retained = set(), set()
            units = book["primary_units"]
            if name != "U44":
                for k, rotation in observer.plans.items():
                    donor, dest = rotation.transfers[0]
                    pair = k, market.inputs.names[dest]
                    executed = k in admitted and pair in buys
                    held = k in admitted and units[k, dest] > 1e-12
                    if executed:
                        purchased.add(k)
                    if held:
                        retained.add(k)
                    data["ESECUZIONE"].append(dict(bps=bps, lag=lag, slip=slip, confirm=confirm,
                        opening=days[k], donor=market.inputs.names[donor], challenger=pair[1],
                        admitted=k in admitted, purchased=executed, retained_after_stop=held,
                        bought_and_stopped=bool(executed and pair in stopped), a_weight=float(tape[k, donor]),
                        challenger_weight=float(tape[k, dest])))
            opt = dict(bps=bps, lag=lag, slip=slip, confirm=confirm, rule=name)
            for title, a, b in terminal + monthly:
                row = outcome(days, path, a, b, False)
                kept = [x for x in broker if a <= x["index"] < b]
                data["CONTI"].append(dict(opt, period=title, **row, orders=len(kept),
                    fees=sum(r["cost_eur"] for r in kept), admitted=sum(a <= k < b for k in admitted),
                    purchased=sum(a <= k < b for k in purchased), retained_after_stop=sum(a <= k < b for k in retained),
                    stops=sum(a <= x["signal_index"] < b for x in stops), accounting_error=info["cash_error"],
                    units_error=info["unit_error"]))
            for key, seq in (("ORDINI", broker), ("STOP", stops)):
                k_column = "index" if key == "ORDINI" else "signal_index"
                data[key].extend(dict(opt, date=days[x[k_column]], **x) for x in seq if x[k_column] >= start)
            data["NAV"].extend(dict(opt, date=d, nav=float(v / anchor)) for d, v in zip(days[start:], path[start:, 0]))
            del book, saved
        print("Replay", case, "historical marks", len(trace), flush=True)
    for name, records in data.items():
        pd.DataFrame(records).to_csv(out / f"{name}.csv", index=False)
    return qa


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--rank", type=Path, required=True)
    cli.add_argument("--captures", type=Path, required=True)
    cli.add_argument("--output", type=Path, required=True)
    cli.add_argument("--u19", type=Path, default=Path("u55_data/u19"))
    opts = cli.parse_args()
    opts.output.mkdir(exist_ok=True, parents=True)
    paths = {}
    for key, name in {"bars": "OLC100_20261112_SOURCE_FINAL.zip", "overlap": "OLC100_CAPTURE_RECHECK_20261112.zip",
                      "pairs": "OLC100_FORWARD_TOP2_20261112_VERIFICATO.zip"}.items():
        paths[key], = opts.captures.rglob(name)
    with np.load(opts.rank / "TAIL_TR.npz", allow_pickle=False) as data:
        tail = dict(data)
    scores = pd.read_csv(opts.rank / "SCORES_LOCAL_TR.csv", parse_dates=["signal_date"],
                         float_precision="round_trip")
    study = Study()
    base = study.previous.state("TR")
    market, fit, activation, marks, mapping, risk = read_sources(study, base, tail, scores, paths, opts.u19)
    mapping.to_csv(opts.output / "MAPPING_TR.csv", index=False)
    risk.to_csv(opts.output / "RISCHIO_TR.csv", index=False)
    planned, tape, plans_equal = plan(study, market, fit, activation, marks, raw_prices(tail), opts.output)
    qa = compare(study, market, fit, activation, marks, planned, tape, opts.output)
    fits = pd.DataFrame(fit.audits)
    assert fits.cutoff.le(BEGIN).all() and (fits.last_maturity < fits.cutoff).all()
    meta = dict(prefix=qa, historical_weekly_plans_match=plans_equal, target_plans=len(planned),
                last_eligible_veto_maturity=str(fits.loc[fits.cutoff.eq(BEGIN), "last_maturity"].max()),
                period_start=str(BEGIN.date()), period_end=str(END.date()))
    (opts.output / "QA_REPLAY.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main()
