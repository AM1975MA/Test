"""Replay the U58 protection rule and an exposure-matched constant control."""

import argparse
from collections import defaultdict
from dataclasses import replace
from hashlib import file_digest
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(Path("u47_robustezza").resolve()))
from core47 import CASES, FrozenCore, Predictor, Recorder, Study, load_prices
from run45 import known_gate
from run46 import by_period
from universe import cluster_sample

BEGIN = pd.Timestamp("2026-07-01")
END = pd.Timestamp("2026-11-26")
NOV = pd.Timestamp("2026-11-12")


def signal(prices, dates):
    values = pd.DataFrame(prices.close, index=prices.dates)
    momentum = (values.shift(1) / values.shift(22) - 1).to_numpy()
    daily = np.log(values).diff().to_numpy()
    asof = values.ffill(limit=2).shift(1).to_numpy()
    months = prices.dates.to_period("M")
    refresh = set(np.flatnonzero(np.r_[True, months[1:] != months[:-1]]))
    ids, labels = np.array([], dtype=int), np.array([], dtype=int)
    holding = False
    rows = []
    for k, date in enumerate(prices.dates):
        if k in refresh:
            ids, labels, _ = cluster_sample(daily[max(0, k - 126):k], np.isfinite(asof[k]))
            cluster_date = date
            if len(ids):
                group_sizes = np.bincount(labels)
                sort = np.argsort(labels, kind="stable")
                blocks = np.split(ids[sort], np.cumsum(group_sizes)[:-1])
        if date not in dates:
            continue
        positive, valid = 0, 0
        for members in blocks if len(ids) else ():
            moves = momentum[k, members]
            sample = moves[np.isfinite(moves)]
            if 2 * len(sample) >= len(members):
                valid += 1
                positive += bool(np.median(sample) > 0)
        if valid >= 8:
            if 3 * positive <= valid:
                holding = True
            elif 2 * positive >= valid:
                holding = False
        rows.append(dict(date=date, last_close=prices.dates[k - 1], cluster_date=cluster_date,
                         clusters=len(blocks) if len(ids) else 0, valid=valid, positive=positive,
                         breadth=positive / valid if valid >= 8 else np.nan, defense=holding))
    result = pd.DataFrame(rows)
    np.testing.assert_array_equal(result.date, dates)
    assert (result.last_close < result.date).all()
    return result


def extend_market(study, opts):
    sys.path[:0] = [str(HERE.parent / name) for name in ("u55", "u56")]
    import run55
    import replay56
    import forward

    with opts.input.open("rb") as raw:
        assert file_digest(raw, "sha256").hexdigest() == "8c9c72d8eb704e6d74fc8fa8ae6a664d6d7c00df6f1eeb6cfec6b1e83f67aa90"
    bars = pd.read_csv(opts.input, parse_dates=["date"], float_precision="round_trip")
    quotes = {t: g.set_index("date").sort_index() for t, g in bars.groupby("ticker")}
    price_bridge = forward.price_bridge
    bridge_risk = forward.bridge_risk
    risk_extended = replay56.risk_with_extension(bridge_risk)
    audit, usa_extended = [], None

    def prices(old, market, capture, overlap):
        q, qa = price_bridge(old, market, capture, overlap)
        return (replay56.extend_eu(q, quotes, audit, capture) if market == "EU" else q), qa

    def risk(old, q, market, ddfirst, v6, usa):
        nonlocal usa_extended
        if market != "EU":
            return bridge_risk(old, q, market, ddfirst, v6, usa)
        usa_extended = replay56.extend_macro(usa, quotes, audit)
        return risk_extended(old, q, market, ddfirst, v6, usa_extended)

    def finalize(q, v6):
        port, = (opts.replay_root / "u19" / "sources").rglob("V6_PORT_SOURCE.py")
        replay56.finish_v6(q, usa_extended, v6, port)

    source = pd.read_csv(HERE.parent / "u55/results/SCORES_LOCAL_EU.csv", parse_dates=["signal_date"],
                         float_precision="round_trip")
    local = pd.concat([study.local, source.loc[source.signal_date.ge(BEGIN), study.local.columns]],
                      ignore_index=True)
    with patch.multiple(forward, price_bridge=prices, bridge_risk=risk):
        market, marks, _, _ = run55.market_tail(study, opts.replay_root / "captures", source, local,
                                               end=END, finish_state=finalize)
    fit = Predictor(market.items, market.truth)
    activation = next(k for k in market.items if known_gate(fit, market.days[k]))
    raw, _ = load_prices("EU")
    n = market.days.get_loc(BEGIN) + 1
    q = market.ctx[0]
    columns = [market.inputs.names.index(t) for t in raw.names]
    observed = q["observed"][n:, columns]
    extra = market.days[n:]
    raw = replace(raw, dates=raw.dates.append(extra),
                  open=np.vstack([raw.open, np.where(observed, q["O"][n:, columns], np.nan)]),
                  close=np.vstack([raw.close, np.where(observed, q["C"][n:, columns], np.nan)]))
    return market, fit, activation, marks, raw


class Size:
    def __init__(self, cuts):
        self.cuts = cuts

    def after(self, k, target, gross, state):
        return target, gross * (1 - self.cuts[k])


def outcome(dates, path, begin, end, annualize):
    assert end > begin
    nav = path[begin:end + 1, 0]
    ret = nav[-1] / nav[0] - 1
    dd = np.min(nav / np.maximum.accumulate(nav) - 1)
    cagr = (ret + 1) ** (365.2425 / (dates[end] - dates[begin]).days) - 1 if annualize else np.nan
    return dict(begin=dates[begin], end=dates[end], cagr=cagr, ret=ret, maxdd=dd,
                primary_target=path[begin:end, 1].mean(), invested=path[begin:end, 12].mean(),
                turnover=path[begin:end, 4].sum())


def run_market(study, prepared, forward, tables):
    market, fit, activation, marks, raw = prepared
    dates = market.days
    start = dates.get_loc(BEGIN) if forward else 0
    stop = len(dates) - 1
    reference = pd.read_csv(HERE.parent / ("u56/results/NAV.csv" if forward else "u57/results/NAV.csv"),
                            parse_dates=["date"], float_precision="round_trip")
    scope = "POST_LUGLIO" if forward else "STORICO"
    # Build the hysteresis state through its warm-up, including pre-replay prices.
    sig = signal(raw, raw.dates[raw.dates >= dates[0] - pd.Timedelta(days=100)])
    sig = sig.set_index("date").loc[dates].rename_axis("date").reset_index()
    # The audit recomputes with the same 100-day start for the hysteresis state.
    for k in (len(dates) // 2, len(dates) - 3):
        n = raw.dates.get_loc(dates[k]) + 1
        cl = raw.close[:n].copy()
        cl[-1] *= 1.17
        altered = replace(raw, dates=raw.dates[:n], close=cl, open=raw.open[:n])
        test = signal(altered, altered.dates[altered.dates >= dates[0] - pd.Timedelta(days=100)])
        test = test.set_index("date").loc[dates[:k + 1]].rename_axis("date").reset_index()
        pd.testing.assert_frame_equal(test, sig.iloc[:k + 1], check_exact=True)
    tables["SEGNALE"].extend(sig.iloc[start:].assign(sample=scope, market=market.name).to_dict("records"))

    tapes = {}
    for case in CASES[:2]:
        collector = Recorder(market, fit, activation)
        history, _, _ = study.run(market, case, collector)
        tapes[case[0]] = collector.tape
        del history

    def slices(base):
        if forward:
            return [("INTERO", start, stop), ("NOVEMBRE_12_26", dates.get_loc(NOV), stop)]
        old = by_period(dates, base[:, 0])
        return [(r["period"], dates.get_loc(r["begin"]), dates.get_loc(r["end"])) for r in old]

    for case in CASES:
        bps, lag, slip, confirm = case
        tape = tapes[bps]
        if lag:
            tape = np.vstack((tape[:1], tape[:-1]))
        frozen = FrozenCore(tape)
        book, info, bank = study.run(market, case, frozen, save=True)
        base = book["ledger"].copy()
        match = reference.query('rule == "U44" and bps == @bps and lag == @lag and slip == @slip and confirm == @confirm')
        if not forward:
            match = match[match.market.eq(market.name)]
        np.testing.assert_array_equal(match.date, dates[start:])
        nav = base[start:, 0] / base[start, 0] if forward else base[:, 0]
        np.testing.assert_array_equal(match.nav, nav)
        if forward:
            previous = pd.read_csv("u52_conferma_coppia/results/NAV.csv", parse_dates=["date"],
                                   float_precision="round_trip")
            prior = previous.query('market=="EU" and rule == "U44" and bps == @bps and lag == @lag '
                                   'and slip == @slip and confirm == @confirm')
            np.testing.assert_array_equal(prior.nav, base[:start + 1, 0])
        today = sig.defense.shift(lag, fill_value=False).to_numpy()
        cut = np.where(today, .25, 0.)
        cut[:start] = 0.
        weight = base[start:stop, 1]
        share = np.average(cut[start:stop], weights=weight)
        constant = np.zeros_like(cut)
        constant[start:] = share
        ident = dict(market=market.name, sample=scope, bps=bps, lag=lag, slip=slip, confirm=confirm)
        variants = [("U44", base, info, bank["kwargs"], np.zeros_like(cut))]
        del book, bank
        for label, cuts in (("AMPIEZZA", cut), ("QUOTA_COSTANTE", constant)):
            updated, balances, records = study.run(market, case, frozen, Size(cuts), save=True)
            path = updated["ledger"].copy()
            np.testing.assert_array_equal(path[:start + 1, 0], base[:start + 1, 0])
            if label == "AMPIEZZA":
                opens = np.flatnonzero(cuts[:stop] > 0)
                first = opens[0] if len(opens) else stop
                np.testing.assert_array_equal(path[:first + 1, 0], base[:first + 1, 0])
            variants.append((label, path, balances, records["kwargs"], cuts))
            del updated, records
        for label, path, balances, logs, cuts in variants:
            assert max(balances["cash_error"], balances["unit_error"]) < 1e-9
            for window, first, last in slices(base):
                fees = sum(r["cost_eur"] for r in logs["broker_log"] if first <= r["index"] < last)
                stops = sum(first <= r["signal_index"] < last for r in logs["event_log"])
                row = outcome(dates, path, first, last, not forward)
                tables["CONTI"].append(dict(ident, rule=label, period=window, **row, fees=fees, stops=stops,
                                           mean_cut=share, sessions_cut=int((cuts[first:last] > 0).sum()),
                                           account_error=max(balances["cash_error"], balances["unit_error"])))
            tables["NAV"].extend(dict(ident, rule=label, date=d, nav=n / path[start, 0], primary_weight=f,
                                      invested=e, cut=c) for d, (n, f, e, c) in zip(
                dates[start:], zip(path[start:, 0], path[start:, 1], path[start:, 12], cuts[start:])))
        print(scope, market.name, case, "defense days", int((cut[start:stop] > 0).sum()),
              "matched haircut", round(share, 4), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--replay-root", type=Path, default=Path("u55_data"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--markets", nargs="+", choices=["USA", "EU", "TR", "EU_FORWARD"],
                        default=["USA", "EU", "TR", "EU_FORWARD"])
    opts = parser.parse_args()
    study = Study()
    tables = defaultdict(list)
    for name in opts.markets:
        forward = name == "EU_FORWARD"
        prepared = extend_market(study, opts) if forward else (*study.market(name), load_prices(name)[0])
        run_market(study, prepared, forward, tables)
    opts.output.mkdir(parents=True, exist_ok=True)
    for name, records in tables.items():
        pd.DataFrame(records).to_csv(opts.output / f"{name}.csv", index=False)


if __name__ == "__main__":
    main()
