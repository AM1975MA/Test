"""Quantile walk-forward a cinque aperture del portafoglio ombra U44."""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.linear_model import QuantileRegressor


HERE = Path(__file__).resolve().parent
INPUT = HERE.parent / "u86" / "results"
FEATURES = ["past_log_return_5", "past_downside_rms_20"]
START = pd.Timestamp("2022-01-01")
PREFIX = pd.Timestamp("2023-06-15")
TAU = 0.10
HORIZON = 5


def build_panel(rows):
    rows = rows.sort_values("date").set_index("date")
    if not rows.index.is_unique or not np.isfinite(rows.core).all() or (rows.core <= 0).any():
        raise ValueError("Serie core non valida")
    log_value = np.log(rows.core)
    daily = log_value.diff()
    dates = rows.index.to_series()
    panel = pd.DataFrame(index=rows.index)
    panel["decision_date"] = dates.shift(1)
    panel["maturity"] = dates.shift(-HORIZON)
    panel["y"] = log_value.shift(-HORIZON) - log_value
    panel[FEATURES[0]] = log_value.diff(5).shift(1)
    panel[FEATURES[1]] = daily.clip(upper=0).pow(2).rolling(20).mean().pow(0.5).shift(1)
    return panel.rename_axis("execution").reset_index()


def forecast(panel):
    usable = panel.dropna(subset=FEATURES)
    live = usable.loc[usable.execution >= START]
    forecasts = []
    for month, test in live.groupby(live.execution.dt.to_period("M")):
        train = usable.loc[usable.maturity < month.start_time]
        latest = train.maturity.max()
        assert latest <= test.decision_date.min() and train.y.notna().all()
        assert (test.decision_date < test.execution).all()
        model = QuantileRegressor(quantile=TAU, alpha=0, solver="highs")
        model.fit(train[FEATURES], train.y)
        q_linear = model.predict(test[FEATURES])
        q_history = train.y.quantile(TAU, interpolation="linear")
        forecasts.append(test.assign(
            latest_train_maturity=latest, n_train=len(train), q_linear=q_linear,
            q_history=q_history, below_history=(q_linear < q_history).astype(int),
        ))
    return pd.concat(forecasts, ignore_index=True)


def check_target(panel, archived):
    left = panel.set_index("execution")[["maturity", "y"]]
    right = archived.set_index("date").sort_index()
    pd.testing.assert_index_equal(left.index, right.index, check_names=False)
    pd.testing.assert_series_equal(left.maturity, right.maturity, check_names=False)
    np.testing.assert_allclose(left.y, right.outcome_cash, rtol=0, atol=1e-12, equal_nan=True)


def check_prefix(rows, full):
    short = forecast(build_panel(rows.loc[rows.date <= PREFIX]))
    past = full.loc[full.execution <= PREFIX].reset_index(drop=True)
    columns = ["execution", "decision_date", "latest_train_maturity", "n_train",
               *FEATURES, "q_linear", "q_history", "below_history"]
    pd.testing.assert_frame_equal(short[columns], past[columns], rtol=0, atol=1e-12)
    return len(short)


def pinball(errors):
    return np.maximum(TAU * errors, (TAU - 1) * errors)


def bootstrap_delta(daily_delta):
    rng = np.random.default_rng(20261202)
    block = 20
    n = len(daily_delta)
    starts = rng.integers(0, n, size=(2000, (n + block - 1) // block))
    indices = ((starts[:, :, None] + np.arange(block)) % n).reshape(2000, -1)[:, :n]
    means = daily_delta[indices].mean(axis=1)
    return np.quantile(means, [0.025, 0.975])


def evaluate(scored, n_prefix):
    valid = scored.dropna(subset=["y"])
    assert len(scored) - len(valid) == HORIZON
    linear_loss = pinball(valid.y - valid.q_linear)
    history_loss = pinball(valid.y - valid.q_history)
    delta = linear_loss - history_loss
    low, high = bootstrap_delta(delta.to_numpy())
    # Each offset uses non-overlapping five-session outcomes.
    offset_deltas = [delta.iloc[offset::HORIZON].mean() for offset in range(HORIZON)]
    return dict(first_execution=valid.execution.min(), last_execution=valid.execution.max(),
                last_maturity=valid.maturity.max(), n=len(valid), n_forecasts=len(scored),
                n_prefix_checked=n_prefix, pinball_linear=linear_loss.mean(),
                pinball_history=history_loss.mean(), delta_linear_minus_history=delta.mean(),
                delta_lo95=low, delta_hi95=high,
                loss_reduction_pct=100 * (1 - linear_loss.mean() / history_loss.mean()),
                tail_frequency_linear=(valid.y < valid.q_linear).mean(),
                tail_frequency_history=(valid.y < valid.q_history).mean(),
                n_favorable_offsets=int(np.count_nonzero(np.array(offset_deltas) < 0)),
                offset_delta_min=min(offset_deltas), offset_delta_max=max(offset_deltas),
                n_below_history=int(valid.below_history.sum()))


def main():
    base = pd.read_csv(INPUT / "BASE_RISERVA.csv.gz", parse_dates=["date"])
    archived = pd.read_csv(INPUT / "RIENTRO_PREVISIONI.csv.gz",
                           usecols=["date", "market", "maturity", "outcome_cash"],
                           parse_dates=["date", "maturity"])
    base = base.loc[base.bps == 15]
    assert set(base.market) == {"USA", "EU", "TR"}
    summaries, forecasts = [], []
    for market in ("USA", "EU", "TR"):
        rows = base.loc[base.market == market]
        panel = build_panel(rows)
        check_target(panel, archived.loc[archived.market == market])
        scored = forecast(panel)
        n_prefix = check_prefix(rows, scored)
        summaries.append(dict(market=market, **evaluate(scored, n_prefix)))
        forecasts.append(scored.assign(market=market))
    summary = pd.DataFrame(summaries)
    summary.to_csv(HERE / "SINTESI.csv", index=False, float_format="%.12g")
    pd.concat(forecasts, ignore_index=True).to_csv(
        HERE / "PREVISIONI.csv.gz", index=False, float_format="%.15g",
        compression={"method": "gzip", "mtime": 0},
    )
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
