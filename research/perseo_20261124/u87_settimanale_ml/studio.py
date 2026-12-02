"""Weekly risk overlay on archived local U75 opening NAVs."""
import hashlib
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd


HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "u86/results/BASE_U75.csv.gz"
ENGINE = HERE.parent / "u74/studio.py"
START = pd.Timestamp("2022-01-01")
CUT = pd.Timestamp("2023-06-15")
FEATURES = ["return5", "return20", "downside20"]
LABELS = ["exit_benefit", "early_benefit"]
PRED = ["pred_exit", "pred_early"]
POLICIES = ["U75", "ML", "DUE_SETTIMANE", "FISSO_75"]
SCENARIOS = [(15, 0), (30, 0), (15, 1), (30, 1)]


def load_engine():
    sources = {
        INPUT: "1d9a342982fe22d8c2890beeab83b9523d95c796f4c328bad1cd40bbbcfff040",
        ENGINE: "ce8af3ab65924ebb4a4689bf3d1e5055a8ccb4198bec00489a56d3bf28e4bad4",
    }
    for path, digest in sources.items():
        assert hashlib.sha256(path.read_bytes()).hexdigest() == digest
    spec = importlib.util.spec_from_file_location("u74_portfolio", ENGINE)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    sys.dont_write_bytecode = True
    spec.loader.exec_module(module)
    return module


def weekly(nav):
    assert nav.index.is_monotonic_increasing and nav.index.is_unique and nav.gt(0).all()
    dates = nav.index.to_series()
    weeks = dates.dt.to_period("W-SUN")
    first = weeks.ne(weeks.shift())
    log_value = np.log(nav)
    frame = pd.DataFrame({
        "known": dates.shift(), "week_start": weeks.dt.start_time,
        "return5": log_value.diff(5).shift(), "return20": log_value.diff(20).shift(),
        "downside20": log_value.diff().clip(upper=0).pow(2).rolling(20).mean().pow(0.5).shift(),
    }).loc[first]
    # No missing ISO week can silently extend a one- or two-week target.
    assert frame.week_start.diff().dropna().eq(pd.Timedelta(weeks=1)).all()
    assert (frame.known.dropna() < frame.week_start.iloc[1:]).all()
    price = nav.reindex(frame.index)
    frame["r1"] = price.shift(-1) / price - 1
    frame["r2"] = price.shift(-2) / price - 1
    frame["maturity"] = frame.index.to_series().shift(-2)
    loss1, loss2 = -frame.r1.clip(upper=0), -frame.r2.clip(upper=0)
    frame["exit_benefit"] = -frame.r2 + np.minimum(loss1, loss2) - 0.0038
    frame["early_benefit"] = frame.r1
    return frame.rename_axis("execution")


def forecast(nav):
    frame = weekly(nav).dropna(subset=FEATURES)
    live = frame.loc[START:].copy()
    live["latest_train"] = pd.NaT
    live["n_train"] = 0
    for month, test in live.groupby(live.index.to_period("M")):
        cutoff = min(month.start_time, test.week_start.iloc[0])
        train = frame.loc[frame.maturity < cutoff]
        assert train.maturity.max() <= test.known.min() and len(train) >= 50
        x = train[FEATURES].to_numpy()
        y = train[LABELS].to_numpy()
        scale = np.std(x, axis=0)
        scale[scale == 0] = 1
        z = (x - x.mean(axis=0)) / scale
        coef = np.linalg.solve(z.T @ z / len(z) + 0.25 * np.eye(len(FEATURES)),
                               z.T @ (y - y.mean(axis=0)) / len(z))
        query = (test[FEATURES].to_numpy() - x.mean(axis=0)) / scale
        live.loc[test.index, PRED] = y.mean(axis=0) + query @ coef
        live.loc[test.index, "n_train"] = len(train)
        live.loc[test.index, "latest_train"] = train.maturity.max()
    return live


def schedules(forecasts):
    result = {policy: {} for policy in POLICIES}
    last_exit = -3
    early = False
    last_month = None
    for i, row in enumerate(forecasts.itertuples()):
        date = row.Index
        month = date.to_period("M")
        if month != last_month:
            result["FISSO_75"][date] = (0.75, row.known, "peso")
            last_month = month
        age = i - last_exit
        if age >= 3 and row.pred_exit > 0:
            last_exit = i
            early = False
            for name in ("ML", "DUE_SETTIMANE"):
                result[name][date] = (0.5, row.known, "uscita")
        elif age == 1 and row.pred_early > 0:
            early = True
            result["ML"][date] = (1., row.known, "rientro_anticipato")
        elif age == 2:
            result["DUE_SETTIMANE"][date] = (1., row.known, "rientro_scadenza")
            if not early:
                result["ML"][date] = (1., row.known, "rientro_scadenza")
    return result


def replay(nav, schedule, bps, lag, engine):
    rules, actions = {}, {}
    for signal, (target, known, kind) in schedule.items():
        i = nav.index.get_loc(signal) + lag
        if i < len(nav):
            date = nav.index[i]
            assert known < signal <= date
            rules[date] = (target, known, np.nan, np.nan)
            actions[date] = (signal, kind)
    case = engine.Case("settimanale", bps=bps, tickets=2 * bps / 15)
    ledger = engine.account(nav, rules, case)
    np.testing.assert_allclose(ledger.pre.iloc[1:],
                               (ledger.cash.shift() + ledger.units.shift() * nav).iloc[1:], rtol=1e-12)
    trades = ledger.loc[ledger.fee > 0, ["known", "target", "u44", "trade", "fee", "pre", "post"]].copy()
    trades = trades.rename(columns={"u44": "u75_open"})
    trades["signal"] = [actions[d][0] for d in trades.index]
    trades["action"] = [actions[d][1] for d in trades.index]
    trades["units_change"] = trades.trade / trades.u75_open
    np.testing.assert_allclose(trades.fee, case.tickets + trades.trade.abs() * bps / 10000, rtol=1e-12)
    return ledger, trades


def summarize(ledger, trades, engine):
    rows = []
    for window, start in [("intero", "2020"), ("attivo", "2022"), ("2024+", "2024"),
                          ("lug26+", "2026-07-01")]:
        data = ledger.loc[start:]
        wealth = data.pre.copy()
        wealth.iloc[-1] = data.post.iloc[-1]
        metrics = engine.stats(wealth)
        transactions = trades.loc[trades.index >= data.index[0]]
        rows.append(dict(window=window, first=data.index[0], last=data.index[-1], **metrics,
                         mean_exposure=data.exposure.iloc[:-1].mean(), orders=len(transactions),
                         extra_fees=transactions.fee.sum(),
                         turnover_notional=transactions.trade.abs().sum(),
                         n_exit=transactions.action.eq("uscita").sum(),
                         n_early=transactions.action.eq("rientro_anticipato").sum()))
    return rows


def bootstrap(monthly):
    pnl = pd.concat(monthly, axis=1).dropna()
    # All local calendars cover the same nominal monthly return intervals.
    assert len(pnl) == 58
    n = len(pnl)
    starts = np.random.default_rng(87).integers(0, n, size=(2000, (n + 5) // 6))
    picks = ((starts[:, :, None] + np.arange(6)) % n).reshape(2000, -1)[:, :n]
    rows = []
    for market in ("USA", "EU", "TR"):
        ml, baseline = pnl[market, "ML"].to_numpy(), pnl[market, "U75"].to_numpy()
        differences = np.exp(12 * ml[picks].mean(axis=1)) - np.exp(12 * baseline[picks].mean(axis=1))
        low, high = np.quantile(differences, [.025, .975])
        rows.append(dict(market=market, months=n, delta_cagr=np.exp(12*ml.mean())-np.exp(12*baseline.mean()),
                         low95=low, high95=high))
    return pd.DataFrame(rows)


def save(frame, name):
    frame.to_csv(HERE / name, index=False, float_format="%.13g",
                 compression={"method": "gzip", "mtime": 0} if name.endswith(".gz") else None)


def main():
    engine = load_engine()
    source = pd.read_csv(INPUT, parse_dates=["date"], float_precision="round_trip")
    books = {(m, int(c)): g.set_index("date").nav for (m, c), g in source.groupby(["market", "bps"])}
    summaries, predictions, navs, orders, audits = [], [], [], [], []
    monthly = {}
    for market in ("USA", "EU", "TR"):
        original = books[market, 15]
        full = forecast(original)
        short = forecast(original.loc[:CUT])
        columns = ["known", "latest_train", "n_train", *FEATURES, *PRED]
        pd.testing.assert_frame_equal(short[columns], full.loc[short.index, columns], rtol=0, atol=1e-13)
        schedule, truncated = schedules(full), schedules(short)
        predictions.append(full.reset_index().assign(market=market))
        for bps, lag in SCENARIOS:
            base = books[market, bps]
            assert original.index.equals(base.index)
            for name in POLICIES:
                tags = dict(market=market, bps=bps, lag=lag, policy=name)
                assert truncated[name] == {d: x for d, x in schedule[name].items() if d <= CUT}
                ledger, trades = replay(base, schedule[name], bps, lag, engine)
                prior, old_orders = replay(base.loc[:CUT], truncated[name], bps, lag, engine)
                pd.testing.assert_frame_equal(prior, ledger.loc[prior.index])
                pd.testing.assert_frame_equal(old_orders, trades.loc[trades.index <= CUT], check_dtype=False)
                if name == "U75":
                    np.testing.assert_allclose(ledger.pre, base * (engine.INITIAL / base.iloc[0]), rtol=1e-12)
                if bps == 15 and lag == 0 and name in ("U75", "ML"):
                    active = ledger.pre.loc["2022":]
                    monthly[market, name] = np.log(active.groupby(active.index.to_period("M")).first()).diff()
                audits.append(dict(**tags, prefix_last=prior.index[-1], prefix_forecasts=len(short),
                                   prefix_orders=len(old_orders), first_train=full.n_train.iloc[0],
                                   max_nav_prefix_error=(prior.pre-ledger.loc[prior.index,"pre"]).abs().max()))
                summaries.extend({**tags, **row} for row in summarize(ledger, trades, engine))
                if not trades.empty:
                    orders.append(trades.reset_index().assign(**tags))
                navs.append(ledger[["pre", "post", "exposure"]].reset_index().assign(**tags))
    save(pd.DataFrame(summaries), "SINTESI.csv")
    save(pd.concat(predictions), "PREVISIONI.csv.gz")
    save(pd.concat(orders), "ORDINI.csv.gz")
    save(pd.concat(navs), "NAV.csv.gz")
    save(pd.DataFrame(audits), "AUDIT.csv")
    save(bootstrap(monthly), "INTERVALLI.csv")
    primary = pd.DataFrame(summaries).query("bps==15 and lag==0 and window=='attivo'")
    print(primary[["market", "policy", "cagr", "maxdd", "mean_exposure", "orders", "extra_fees"]].to_string(index=False))


if __name__ == "__main__":
    main()
