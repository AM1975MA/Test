"""AD01 and AD01B: reconciliation of six ET55 scenarios, independent of the simulator.

The public ledger omits fill prices and quantities. It supports a cash roll-forward
and checks on recorded NAV, not an independent repricing of open positions.
All rates and logs are fractions. Three nested windows are NOT additional trials.
Plan-date omissions are a post-hoc check, not the prespecified calendar screen.
"""
from pathlib import Path
import math

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SRC = HERE.parent / "et55" / "out"
KEY = ["market", "group", "model"]


def read(name, dates=()):
    return pd.read_csv(SRC / f"{name}.csv", parse_dates=list(dates), float_precision="round_trip")


def checked(frame, index):
    return frame.set_index(index, verify_integrity=True).sort_index()


def drawdown(values):
    high = values[0]
    low = 0.0
    for value in values:
        high = max(high, value)
        low = min(low, value / high - 1.0)
    return low


def verify(market, accounts, months, years, forecast, nav, ticks, scenario):
    rate = 0.003 if scenario in ("cost", "joint") else 0.0015
    assert nav.index[[0, -1]].tolist() == [pd.Timestamp("2020-01-02"), pd.Timestamp("2026-11-02")]
    assert np.isfinite(nav).all().all() and (nav > 0).all().all() and nav.iloc[0].eq(1e4).all()
    assert ticks.market.eq(market).all() and ticks.scenario.eq(scenario).all()
    assert not ticks.duplicated(KEY + ["ticker", "date", "kind"]).any()
    assert ticks.kind.isin(["REBALANCE", "STOP"]).all() and ticks.loc[ticks.kind == "STOP", "notional"].lt(0).all()
    assert ticks.date.isin(nav.index[:-1]).all() and ticks.notional.ne(0).all()
    assert np.isfinite(ticks[["notional", "fee"]]).all().all()
    paths = set(accounts.loc[market].index.droplevel(-1))
    assert paths == set(ticks.groupby(["group", "model"]).groups)
    assert set(nav) == {g + "_" + m for g, m in paths}
    cal = nav.index[~nav.index.to_period("M").duplicated()]
    assert cal.to_period("M").equals(pd.period_range("2020-01", "2026-11", freq="M"))
    origins = forecast.loc[forecast.market == market, ["month", "date", "end"]].drop_duplicates().sort_values("month")
    assert origins.month.tolist() == cal[24:-1].strftime("%Y-%m").tolist()
    assert origins.end.tolist()[:-1] == origins.date.tolist()[1:]
    plan = pd.DatetimeIndex(origins.date.tolist() + [origins.end.iloc[-1]])
    assert plan[-1] == cal[-1] and plan.isin(nav.index).all()

    for group, model in sorted(paths):
        key = market, group, model
        v = nav[group + "_" + model]
        ledger = ticks[(ticks.group == group) & (ticks.model == model)].sort_values("date", kind="stable")
        # Opening NAV is prior to all of the day's orders. Aggregate same-day
        # settlements before assessing the available end-of-day cash balance.
        estimated_fee = 1.0 + ledger.notional.abs() * rate
        err_fee = abs(ledger.fee - estimated_fee).max()
        outflow = (ledger.notional + estimated_fee).groupby(ledger.date).sum().reindex(v.index, fill_value=0)
        cash = 10000.0 - outflow.cumsum()
        assert cash.min() >= -1e-7 and err_fee < 1e-7, key
        # Nonnegative combined value left for holdings at each following open.
        assert (v - cash.shift(1, fill_value=10000.0)).min() > -1e-7, key
        if scenario == "base":
            series = months.loc[key]
            assert series.index.tolist() == origins.month.tolist()
            relatives = v.loc[cal[24:]].to_numpy()
            gross = relatives[1:] / relatives[:-1]
            err_month = max(abs(series.logret - np.log(gross)).max(), abs(series.ret - (gross - 1)).max())
            err_year = 0.0
            for year in range(2020, 2027):
                block = v.loc[cal[12 * (year - 2020)]:cal[min(82, 12 * (year - 2019))]].to_numpy()
                published = years.loc[key + (year,)]
                err_year = max(err_year, abs(block[-1] / block[0] - 1 - published.ret),
                               abs(drawdown(block) - published.mdd))
            assert err_year < 1e-10 and err_month < 1e-10, key
        for y in (2020, 2022, 2024):
            start = cal[12 * (y - 2020)]
            section = v.loc[start:]
            duration = (v.index[-1] - start).days / 365.2425
            values = section.to_numpy()
            r = values[1:] / values[:-1] - 1
            q = ledger.loc[ledger.date >= start].copy()
            base_at_open = section.loc[q.date].to_numpy()
            q["amount"] = q.notional.abs()
            fee = 1.0 + rate * q.amount.to_numpy()
            same = q.duplicated(["date", "ticker"], keep=False)
            amounts = q.loc[same & q.kind.eq("REBALANCE"), "notional"]
            stops = int(q.kind.eq("STOP").sum())
            computed = dict(
                cagr=math.expm1(math.log(values[-1] / values[0]) / duration),
                mdd=drawdown(values), worst=min(r),
                es5=np.mean(sorted(r)[:math.ceil(len(r) * .05)]),
                vol=np.std(r, ddof=1) * 252**.5,
                turnover=math.fsum(q.amount / base_at_open) / duration,
                cost_pa=math.fsum(fee / base_at_open) / duration,
            )
            published = accounts.loc[key + (y,)]
            assert published.orders == len(q) and published.stops == stops, key
            assert abs(values[-1] - published.capital) < 1e-7, key
            errors = {k: abs(val - published[k]) for k, val in computed.items()}
            assert max(errors.values()) < 1e-10, (key, y, errors)
            row = dict(market=market, group=group, model=model, scenario=scenario, year=y,
                       first=str(start.date()), last=str(section.index[-1].date()),
                       sessions=len(section), starting_value=values[0], ending_value=values[-1],
                       **computed, orders=len(q), stops=stops, total_fee=math.fsum(fee),
                       min_cash_eod=cash.loc[start:].min(),
                       buy_and_stop=int((amounts > 0).sum()), sell_and_stop=int((amounts < 0).sum()),
                       stale_reported=published.stale, blocked_reported=published.blocked,
                       abs_error_cagr=errors["cagr"], abs_error_mdd=errors["mdd"],
                       max_abs_error_account=max(errors.values()), max_abs_error_fee=err_fee)
            if scenario == "base":
                row.update(max_abs_error_year=err_year, max_abs_error_month=err_month)
            if y == 2022 and scenario == "base":
                # The two measurements have different date cutoffs. The original
                # monthly screen retains the calendar boundaries for all accounts.
                ratio = v / nav.BASE_UNICA
                delta = np.diff(np.log(ratio.loc[cal[24:]].to_numpy()))
                alt = np.diff(np.log(ratio.loc[plan].to_numpy()))
                assert abs(delta.sum() - alt.sum()) < 1e-10
                row.update(origins_shifted=sum(cal[24:-1] != plan[:-1]),
                           max_monthly_log_gap_vs_unica=abs(delta - alt).max(),
                           log_vs_unica=math.fsum(delta),
                           calendar_ex_best_1=math.fsum(sorted(delta)[:-1]),
                           calendar_ex_best_3=math.fsum(sorted(delta)[:-3]),
                           plan_ex_best_1=math.fsum(sorted(alt)[:-1]),
                           plan_ex_best_3=math.fsum(sorted(alt)[:-3]))
            yield row


def archive(name):
    parts = sorted((SRC.parent / "tables").glob(f"accounts_{name}_*.csv.gz"))
    assert parts, f"Missing ET55 tables for {name} (AD01B, commit 28142772)"
    return pd.concat([pd.read_csv(p, parse_dates=["date"], float_precision="round_trip")
                      for p in parts], ignore_index=True)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so all checks are active.")
    raw = read("accounts")
    scenarios = ["base", "cost", "lag", "joint", "intere", "no_primo_stop"]
    assert set(raw.scenario) == set(scenarios)
    assert not raw.duplicated(KEY + ["scenario", "year"]).any()
    months = checked(read("months"), KEY + ["month"])
    years = checked(read("years"), KEY + ["year"])
    forecast = read("forecasts", ["date", "end"])
    assert (len(raw), len(months), len(years)) == (468, 1508, 182)
    stress_nav = checked(archive("nav"), ["market", "date"])
    orders = archive("orders")
    assert set(orders.market) == set(stress_nav.index.get_level_values(0)) == {"USA", "EU", "TR"}
    assert set(orders.scenario) == set(scenarios)
    rows = []
    for m in ("USA", "EU", "TR"):
        base_nav = checked(read(f"nav_{m}", ["date"]), "date")
        base_orders = read(f"trades_{m}", ["date"])
        for sc in scenarios:
            accounts = checked(raw.loc[raw.scenario == sc], KEY + ["year"])
            nav = stress_nav.loc[m].filter(regex=f"_{sc}$").dropna(axis=1, how="all")
            nav.columns = nav.columns.str.removesuffix("_" + sc)
            ticks = orders.loc[(orders.market == m) & (orders.scenario == sc)].reset_index(drop=True)
            assert nav.index.equals(base_nav.index)
            if sc == "base":
                pd.testing.assert_frame_equal(nav, base_nav, check_exact=True)
                pd.testing.assert_frame_equal(ticks, base_orders, check_exact=True)
            rows.extend(verify(m, accounts, months, years, forecast, nav, ticks, sc))
    result = pd.DataFrame(rows)
    assert len(result) == len(raw) and result.loc[result.year == 2020, "orders"].sum() == len(orders)
    (HERE / "out").mkdir(exist_ok=True)
    base = result.loc[result.scenario == "base"]
    base.to_csv(HERE / "out/check_account.csv", index=False, float_format="%.12g")
    result.loc[result.year == 2022].dropna(axis=1, how="any").to_csv(
        HERE / "out/check_stress.csv", index=False, float_format="%.12g")
    print("ET55:", len(rows), "nested windows,", len(orders), "tickets")
    print(result.filter(regex="error").max().to_string())


if __name__ == "__main__":
    main()
