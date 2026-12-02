"""Common walk-forward ETF timing policies evaluated on U83 trades and cost schedules."""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "u84"))
import studio
from prepara import MARKETS
from studio import performance, simulate, source

FEATURES = ["asset5", "asset21", "relative5", "market21", "volratio", "correlation"]
START = pd.Timestamp("2022-01-01")
FLOOR = 0.5
HURDLE = 0.0038
REGIONS = {"USA": "US", "EU": "EUR", "TR": "EUR"}


def market_panel(cache, market, period):
    directory = cache / period / market
    dates = pd.DatetimeIndex(pd.read_csv(directory / "NAV.csv.gz", usecols=["date"],
                                        parse_dates=["date"]).date.unique()).sort_values()
    plans = pd.read_csv(directory / "SEGNALI.csv", parse_dates=["day", "known"]).sort_values("day")
    assert plans.day.is_unique and (plans.known < plans.day).all()
    close = pd.read_pickle(cache / f"{market}_C.pkl").loc[:dates[-1]]
    opens = pd.read_pickle(cache / f"{market}_O.pkl").reindex(dates)
    benchmark = MARKETS[market]
    log_price = np.log(close.where(close > 0))
    daily = log_price.diff()
    risk = daily.rolling(20).std().replace(0, np.nan)
    market_risk = risk[benchmark]
    bm = log_price[benchmark]
    observations = []
    end_dates = pd.Series(dates, index=dates).shift(-5)
    five_day_returns = opens.shift(-5) / opens - 1
    expressions = {
        "asset5": log_price.diff(5) / (risk * np.sqrt(5)),
        "asset21": log_price.diff(21) / (risk * np.sqrt(21)),
        "relative5": log_price.diff(5).sub(bm.diff(5), axis=0) / (risk * np.sqrt(5)),
        "market21": bm.diff(21) / (market_risk * np.sqrt(21)),
        "volratio": market_risk / daily[benchmark].rolling(63).std().replace(0, np.nan),
        "correlation": daily.rolling(63).corr(daily[benchmark]),
        "weak": log_price.diff(21).lt(0) & log_price.diff(21).notna(),
        "stress": close[benchmark].lt(close[benchmark].rolling(63).mean()) & market_risk.gt(
            market_risk.shift().rolling(252, min_periods=126).quantile(.8)),
        "recover": close.gt(close.ewm(span=5, adjust=False).mean()) & daily.gt(0),
    }
    lagged = {k: v.shift().reindex(dates) for k, v in expressions.items()}
    for n, plan in enumerate(plans.itertuples(index=False)):
        window = dates[dates >= plan.day]
        if n + 1 < len(plans):
            window = window[window < plans.day.iloc[n + 1]]
        for ticker in dict.fromkeys((plan.a, plan.b)):
            if pd.isna(ticker) or ticker not in close or len(window) == 0:
                continue
            df = pd.DataFrame(index=window)
            for name, value in lagged.items():
                series = value[ticker] if isinstance(value, pd.DataFrame) else value
                df[name] = series.reindex(window)
            df["date"] = window
            df["plan"] = plan.day
            df["market"] = market
            df["ticker"] = ticker
            df["sample"] = dates.get_indexer(window) % 5 == 0
            df["maturity"] = end_dates.reindex(window)
            df["outcome"] = five_day_returns[ticker].reindex(window)
            observations.append(df)
    panel = pd.concat(observations, ignore_index=True)
    return panel, dates, opens.columns


def estimate(training, scoring):
    groups = training.groupby(["market", "date"]).ticker.transform("size")
    count_dates = training.groupby("market").date.transform("nunique")
    w = (1 / (groups * count_dates)).to_numpy()
    w /= w.sum()
    x = training[FEATURES].to_numpy()
    y = training.outcome.clip(-.20, .20).to_numpy()
    center = w @ x
    scale = np.sqrt(w @ ((x - center) ** 2))
    scale[scale < 1e-8] = 1.
    z = (x - center) / scale
    ybar = w @ y
    coef = np.linalg.solve((z.T * w) @ z + .25 * np.eye(z.shape[1]), z.T @ (w * (y - ybar)))
    pred = ybar + ((scoring[FEATURES].to_numpy() - center) / scale) @ coef
    return pred, ybar


def predictions(panel, foreign):
    valid = panel[FEATURES].notna().all(axis=1) & np.isfinite(panel[FEATURES]).all(axis=1)
    history = panel.loc[valid & panel["sample"] & panel.outcome.notna()]
    query = panel.loc[valid & (panel.date >= START)]
    scores = pd.Series(np.nan, index=panel.index)
    audit = []
    for period, group in query.groupby(query.date.dt.to_period("M")):
        cutoff = period.start_time
        eligible = history.loc[history.maturity < cutoff]
        for region, test in group.groupby(group.market.map(REGIONS)) if foreign else [("all", group)]:
            train = eligible.loc[eligible.market.map(REGIONS) != region] if foreign else eligible
            if len(train) < 100 or train.date.nunique() < 60:
                continue
            score, prior = estimate(train, test)
            scores.loc[test.index] = score
            audit.append((cutoff, region, train.date.min(), train.maturity.max(), len(train),
                          train.date.nunique(), len(test), prior))
    return scores, audit


def flags_for(group, dates, names, model):
    flag = pd.DataFrame(False, index=dates, columns=names)
    for (_, ticker), rows in group.groupby(["plan", "ticker"], sort=False):
        rows = rows.sort_values("date")
        if model == "stress":
            exit_now = rows.weak.eq(True) & rows.stress.eq(True)
            enter = rows.recover.eq(True)
        else:
            exit_now = rows[model].lt(-HURDLE)
            enter = rows[model].ge(0)
        transitions = np.where(exit_now, 1., np.where(enter, 0., np.nan))
        state = pd.Series(transitions).ffill().fillna(0.).astype(bool)
        flag.loc[rows.date, ticker] = state.to_numpy()
    return flag


def build(cache, period):
    panels, axes = [], {}
    for market in MARKETS:
        frame, dates, names = market_panel(cache, market, period)
        axes[market] = dates, names
        panels.append(frame)
    all_rows = pd.concat(panels, ignore_index=True)
    audits = []
    for model in ["ridge", "foreign"]:
        all_rows[model], fits = predictions(all_rows, model == "foreign")
        audits.extend((model, *row) for row in fits)
    signals = {}
    for market, (dates, names) in axes.items():
        subset = all_rows[all_rows.market == market]
        for model in ["stress", "ridge", "foreign"]:
            flags = flags_for(subset, dates, names, model)
            signals[market, model] = flags
            if model != "foreign":
                signals[market, model + "_lag2"] = flags.shift(1, fill_value=False)
        signals[market, "U83"] = pd.DataFrame(False, index=dates, columns=names)
    return all_rows, signals, audits


def run(cache, out):
    out.mkdir(parents=True, exist_ok=True)
    studio.CACHE = cache
    panel, flags, fits = build(cache, "full")
    truncated, short_flags, _ = build(cache, "prefix")
    keys = ["market", "date", "ticker"]
    prior = panel.set_index(keys).reindex(truncated.set_index(keys).index)
    np.testing.assert_allclose(prior[["ridge", "foreign"]], truncated[["ridge", "foreign"]], equal_nan=True)
    stats, audits, curves, trades, attribution = [], [], [], [], []
    for market in MARKETS:
        for bps in [15, 30]:
            src = source(market, bps)
            short = source(market, bps, "prefix")
            for (name, model), state in flags.items():
                if name != market:
                    continue
                smaller = short_flags[name, model]
                pd.testing.assert_frame_equal(state.loc[smaller.index], smaller)
                nav, accounts, orders, _ = simulate(src, state.to_numpy(), FLOOR, bps)
                short_nav, _, short_orders, _ = simulate(short, smaller.to_numpy(), FLOOR, bps)
                err = (nav.loc[short_nav.index] - short_nav).abs().max()
                assert err < .001 and short_orders == [o for o in orders if o[0] < short.dates[-1]]
                if model == "U83":
                    assert np.max(np.abs(nav - src.nav)) < .001
                audits.append((market, bps, model, src.parity, err, len(orders)))
                curves.append(nav.rename("nav").rename_axis("date").reset_index().assign(
                    market=market, bps=bps, model=model))
                trades.extend((market, bps, model, *o) for o in orders)
                for label, start in [("intero", "2020"), ("attivo", "2022"), ("2024+", "2024"),
                                     ("lug26+", "2026-07-01")]:
                    stats.append(dict(market=market, bps=bps, model=model, window=label,
                                      **performance(nav.loc[start:])))
                    acc = accounts.loc[start:]
                    parts = acc[["avoided", "missed", "other_exposure", "cost_effect"]].sum()
                    diff = np.log((nav.iloc[-1]/nav.loc[start:].iloc[0]) /
                                  (src.nav[-1]/src.nav[src.dates.get_loc(nav.loc[start:].index[0])]))
                    assert abs(parts.sum() - diff) < 1e-7
                    attribution.append(dict(market=market,bps=bps,model=model,window=label,
                                            protected_days=int((acc.legs > 0).sum()),
                                            mean_cash=acc.reserved.mean(), **parts.to_dict()))
    compressed = {"method": "gzip", "mtime": 0}
    def table(rows, columns, name):
        pd.DataFrame(rows, columns=columns.split()).to_csv(out / name, index=False, float_format="%.12g")
    table(fits,"model cutoff region first_training_date last_maturity n n_dates n_scores prior","FIT.csv")
    table(audits,"market bps model parity prefix_error orders","AUDIT.csv")
    pd.DataFrame(stats).to_csv(out/"SINTESI.csv",index=False,float_format="%.12g")
    pd.DataFrame(attribution).to_csv(out/"ATTRIBUZIONE.csv",index=False,float_format="%.12g")
    pd.concat(curves).to_csv(out/"NAV.csv.gz",index=False,float_format="%.12g",compression=compressed)
    pd.DataFrame(trades, columns="market bps model date ticker type notional price fee".split()).to_csv(
        out/"ORDINI.csv.gz",index=False,float_format="%.12g",compression=compressed)
    panel.to_csv(out/"PREVISIONI.csv.gz",index=False,float_format="%.12g",compression=compressed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cache", type=Path, default=Path("work84"))
    parser.add_argument("--out", type=Path, default=HERE / "results")
    args = parser.parse_args()
    run(args.cache, args.out)
