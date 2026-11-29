"""Extend U55 with venue-matched bars that reconcile on the November overlap."""

import argparse
import inspect
import json
from pathlib import Path
import sys
from unittest.mock import patch

import numpy as np
import pandas as pd

CUTOFF = pd.Timestamp("2026-11-12")
END = pd.Timestamp("2026-11-26")
OVERLAP = pd.Timestamp("2026-11-02")
US_MACRO = ("SPY", "HYG", "IEF")
EU_KEYS = {"EXV6.DE", "IS3N.DE", "SXR8.DE", "VVSM.DE"}


def validate(name, frame, q, pos, calendar, audit, raw_anchor=None):
    """Require consistent adjusted closes and check the tradable opens across vendors."""
    old_dates = pd.DatetimeIndex(q["dates"])
    overlap = old_dates[old_dates >= OVERLAP].intersection(frame.index)
    ix = old_dates.get_indexer(overlap)
    valid = q["observed"][ix, pos]
    overlap, ix = overlap[valid], ix[valid]
    after = frame.reindex(calendar)
    factor = frame.adj_close / frame.close
    moves = frame.open * factor
    old_close = q["C"][ix, pos]
    ratios = old_close / frame.adj_close.loc[overlap].to_numpy()
    scale = np.median(ratios) if len(ix) else np.nan
    err = max(abs(ratios / scale - 1)) if len(ix) else np.nan
    full_error = err
    scheme = "FULL_ADJUSTED"
    enough = len(ix) >= 6 and overlap[-1] == CUTOFF and err <= .002
    raw_error = None
    if not enough and len(ix) >= 6 and overlap[-1] == CUTOFF:
        recent = ratios[-4:]
        recent_scale = np.median(recent)
        recent_error = max(abs(recent / recent_scale - 1))
        if recent_error <= .002:
            scale, err, scheme, enough = recent_scale, recent_error, "RECENT_FOUR", True
        elif raw_anchor is not None:
            raw_ratio = raw_anchor.reindex(overlap).to_numpy() / frame.close.loc[overlap].to_numpy()
            raw_error = max(abs(raw_ratio / np.median(raw_ratio) - 1))
            provider_factor = frame.adj_close.loc[overlap] / frame.close.loc[overlap]
            archived_factor = old_close / raw_anchor.reindex(overlap)
            change = (provider_factor / archived_factor).pct_change().abs()
            if raw_error <= .002 and change.iloc[-1] > .002 and change.dropna().iloc[:-1].max() <= .002:
                scale, err, scheme, enough = ratios[-1], raw_error, "RAW_AGREEMENT_ADJUSTMENT_BREAK", True
    open_err = max(abs(moves.loc[overlap].to_numpy() * scale / q["O"][ix, pos] - 1)) if len(ix) else np.nan
    actual = after[["open", "high", "low", "close", "adj_close"]].notna().all(axis=1).to_numpy()
    audit.append(dict(ticker=name, samples=len(ix), good_anchor=bool(enough), scale=scale,
                      close_error=err, full_adjusted_error=full_error, raw_error=raw_error,
                      reconciliation=scheme, open_error=open_err, tail_bars=int(actual.sum()),
                      calendar_sessions=len(calendar)))
    if not enough or (name in EU_KEYS and (not actual.all() or open_err > .002)):
        raise ValueError(f"Insufficient venue overlap for {name}: {audit[-1]}")
    return after, factor.reindex(calendar).to_numpy() * scale, actual


def extend_eu(q, quotes, audit, capture):
    names = list(q["tickers"])
    dates = pd.DatetimeIndex(q["dates"])
    mandatory = quotes["SXR8.DE"]
    forward = mandatory.index[(mandatory.index > CUTOFF) & (mandatory.index <= END)]
    expected = pd.bdate_range(CUTOFF + pd.Timedelta(days=1), END)
    assert forward.equals(expected)
    assert set(names[:-2]) <= quotes.keys()
    new = dict(q)
    new["dates"] = dates.append(forward).to_numpy()
    valid_open = np.ones((len(forward), len(names)), dtype=bool)
    valid_low = valid_open.copy()
    bars = {key: np.ones_like(valid_open, dtype=float) for key in ("O", "C", "L")}
    for i, name in enumerate(names):
        if "CASH_" in name:
            continue
        with capture.open(f"quotes/EU_{name}.csv") as source:
            raw = pd.read_csv(source, index_col="date", parse_dates=True, usecols=["date", "Close"]).Close
        after, adj, observed = validate(name, quotes[name], q, i, forward, audit, raw_anchor=raw)
        low, high, op, close = (after[x].to_numpy() for x in ("low", "high", "open", "close"))
        usable_low = observed & (low <= np.minimum(op, close) + 1e-10) & (low <= high)
        valid_open[:, i] = observed
        valid_low[:, i] = usable_low
        old = q["C"][-1, i]
        levels = pd.Series(np.r_[old, np.where(observed, close * adj, np.nan)]).ffill().to_numpy()
        bars["C"][:, i] = levels[1:]
        bars["O"][:, i] = np.where(observed, op * adj, levels[:-1])
        bars["L"][:, i] = np.where(usable_low, low * adj, levels[:-1])
    if not valid_open[:, :-2].all():
        raise ValueError(f"Missing opens in extension: {dict(zip(forward.astype(str), valid_open[:, :-2].sum(axis=1)))}")
    for key, value in {**bars, "observed": valid_open, "low_observed": valid_low}.items():
        new[key] = np.vstack([q[key], value])
    return new


def extend_macro(q, quotes, audit):
    old = pd.DatetimeIndex(q["dates"])
    new = dict(q)
    frames = [quotes[name] for name in US_MACRO]
    days = frames[0].index[frames[0].index > CUTOFF]
    assert days[-1] == pd.Timestamp("2026-11-27") and len(days) == 10
    for frame in frames:
        assert frame.index[frame.index > CUTOFF].equals(days)
    extra = np.full((len(days), len(q["tickers"])), np.nan)
    for name in US_MACRO:
        ix = list(q["tickers"]).index(name)
        frame, factor, has = validate(name, quotes[name], q, ix, days, audit)
        assert has.all()
        extra[:, ix] = frame.close.to_numpy() * factor
    new["C"] = np.vstack([q["C"], extra])
    new["dates"] = old.append(days).to_numpy()
    return new


def risk_with_extension(original):
    source = inspect.getsource(original)
    gate = "assert np.all(g[D:]==1.)"
    assert source.count(gate) == 1
    # The old assumption remains checked throughout the original U55 window.
    source = source.replace(gate, "assert np.all(g[D:][pd.DatetimeIndex(q['dates'][D:]) <= CUTOFF]==1.)")
    scope = dict(original.__globals__, CUTOFF=CUTOFF)
    exec(compile(source, "<U55 common risk with November extension>", "exec"), scope)
    return scope[original.__name__]


def finish_v6(q, macro, v6, port):
    dates = pd.DatetimeIndex(q["dates"])
    first = dates.searchsorted(CUTOFF, side="right")
    names = list(q["tickers"])
    close = pd.DataFrame(q["C"], index=dates, columns=names).rename(
        columns={"EUR_CASH_A": "BIL", "EUR_CASH_B": "SHV"})
    when = pd.DatetimeIndex(macro["dates"])
    last = when.searchsorted(dates, side="left") - 1
    assert (last[first:] >= 0).all()
    vals = macro["C"][np.maximum(last, 0), list(macro["tickers"]).index("SPY")]
    close["SPY"] = np.where(last >= 0, vals, np.nan)
    allow = np.column_stack([q["observed"][:, :-2], np.zeros((len(dates), 3), dtype=bool)])
    scope = dict(v6.__dict__)
    exec(compile(port.read_text(), str(port), "exec"), scope)
    alternate = scope["build_v6_state"](close, q["d1"], q["d2"], q["basew"], q["gross"], allowed=allow)
    q["alt"][:, first:] = alternate.alt_idx[:, first:]
    assert np.all(q["alt"][:, first:] < len(names) - 2)
    return pd.DataFrame(dict(date=dates[first:], gross=q["gross"][first:], cap=q["g"][first:],
                             defensive=[names[j] if j >= 0 else "" for j in q["alt"][0, first:]]))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", type=Path, required=True)
    p.add_argument("--replay-root", type=Path, default=Path("u55_data"))
    p.add_argument("--u55-code", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    opts = p.parse_args()
    sys.path.insert(0, str(opts.u55_code.resolve()))
    import run55
    from core47 import Study, Predictor
    from run45 import known_gate
    import forward

    opts.output.mkdir(parents=True, exist_ok=True)
    prices = pd.read_csv(opts.input, parse_dates=["date"], float_precision="round_trip")
    assert not prices.duplicated(["ticker", "date"]).any()
    quotes = {ticker: g.sort_values("date").set_index("date") for ticker, g in prices.groupby("ticker")}
    study = Study()
    audit = []
    bridge_bars = forward.price_bridge
    original_risk = forward.bridge_risk
    new_risk = risk_with_extension(original_risk)
    macro_state = None

    def bar_extension(old, market, capture, overlap):
        q, qa = bridge_bars(old, market, capture, overlap)
        return (extend_eu(q, quotes, audit, capture) if market == "EU" else q), qa

    def risk_extension(old, q, market, ddfirst, v6, usa):
        nonlocal macro_state
        if market != "EU":
            return original_risk(old, q, market, ddfirst, v6, usa)
        macro_state = extend_macro(usa, quotes, audit)
        return new_risk(old, q, market, ddfirst, v6, macro_state)

    def set_defense(q, v6):
        port, = (opts.replay_root / "u19" / "sources").rglob("V6_PORT_SOURCE.py")
        state = finish_v6(q, macro_state, v6, port)
        state.to_csv(opts.output / "RISCHIO_NOVEMBRE.csv", index=False)

    source = pd.read_csv(opts.u55_code / "results/SCORES_LOCAL_EU.csv", parse_dates=["signal_date"],
                         float_precision="round_trip")
    history = pd.concat([study.local, source.loc[source.signal_date.ge(run55.BEGIN), study.local.columns]],
                        ignore_index=True)
    with patch.object(run55, "END", END), patch.multiple(forward, price_bridge=bar_extension,
                                                       bridge_risk=risk_extension):
        try:
            mkt, marks, _, _ = run55.market_tail(study, opts.replay_root / "captures", source, history,
                                                end=END, finish_state=set_defense)
        finally:
            pd.DataFrame(audit).to_csv(opts.output / "RACCORDO_NOVEMBRE.csv", index=False)
        mkt.fit = Predictor(mkt.items, mkt.truth)
        mkt.activation = next(k for k in mkt.items if known_gate(mkt.fit, mkt.days[k]))
        run55.replay(study, mkt, marks, opts.output)

    # The terminal open is priced before orders. Only the underlying prices after
    # that open were appended, so no historical account mark is allowed to change.
    old = pd.read_csv(opts.u55_code / "results/NAV.csv", float_precision="round_trip")
    all_nav = pd.read_csv(opts.output / "NAV.csv", float_precision="round_trip")
    cutoff = all_nav.loc[all_nav.date.le(str(CUTOFF.date()))]
    pd.testing.assert_frame_equal(old.reset_index(drop=True), cutoff.reset_index(drop=True), check_exact=True)
    qa_path = opts.output / "QA_REPLAY.json"
    qa = json.loads(qa_path.read_text())
    qa.update(u55_prefix_rows=len(old), new_sessions=int((pd.bdate_range(CUTOFF, END) > CUTOFF).sum()),
              audited_instruments=len(audit))
    qa_path.write_text(json.dumps(qa, indent=2) + "\n")


if __name__ == "__main__":
    main()
