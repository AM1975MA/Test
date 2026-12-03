"""Confronto storico U75 con la ponderazione U89 attiva dal gennaio 2020."""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
OUT = HERE / 'risultati'
sys.path[:0] = [str(PROJECT / 'u89'), str(PROJECT / 'u88/flussi')]
from archivi_u89 import bars, metrics, u75
from diagnosi import interval
from motore import apply_reserve, capture, core
from pesi_nativi import WeightRule


def decisions(quotes, market):
    opening, closing = bars(quotes, market)
    overnight = np.log(opening / closing.shift()).clip(-0.1, 0.1)
    intraday = np.log(closing / opening).clip(-0.1, 0.1)
    returns = overnight + intraday
    signals = pd.read_csv(PROJECT / 'u75/SEGNALI.csv', parse_dates=['date', 'known'])
    calendar = signals.query('market == @market and bps == 15').set_index('date')
    assert calendar.index.is_unique and calendar.index.is_monotonic_increasing
    assert (calendar.known.dropna().index > calendar.known.dropna()).all()
    calendar = calendar[['a', 'b', 'known']].copy()
    calendar['last_price'] = pd.NaT
    calendar['observations'] = 0
    for field in ('score_a', 'score_b', 'MOMENTO'):
        calendar[field] = np.nan
    for day, pair in calendar.dropna(subset=['a', 'b']).iterrows():
        if pair.a not in returns or pair.b not in returns:
            continue
        history = returns.loc[returns.index < day, [pair.a, pair.b]].tail(63).dropna()
        if history.empty:
            continue
        calendar.at[day, 'last_price'] = history.index[-1]
        calendar.at[day, 'observations'] = len(history)
        a, b = history.sum()
        calendar.loc[day, ['score_a', 'score_b']] = [a, b]
        if len(history) >= 50 and abs(a - b) > 1e-12:
            calendar.at[day, 'MOMENTO'] = float(a > b)
    last = calendar.last_price.dropna()
    assert (last < last.index).all()
    assert calendar.index[0] == pd.Timestamp('2020-01-02')
    return calendar


def save(frame, name):
    comp = {'method': 'gzip', 'mtime': 0} if name.endswith('.gz') else None
    frame.to_csv(OUT / name, index=False, float_format='%.14g', compression=comp)


def run(quotes, root, inputs, cache, market):
    calendar = decisions(quotes, market)
    study, ctx = capture(root, inputs, cache, market)
    import core47
    import storia

    raw, dates, _, _, _, base = ctx
    reference = u75(market)
    prices, plans = storia.rientro.read_inputs()
    frame = prices.query('market == @market and bps == 15').set_index('date')
    local = plans.query('market == @market and bps == 15')
    reserve = storia.rientro.books_for(frame, local, {'U75': {}})['U75']
    reserve = reserve[['known', 'target', 'target_benchmark']]
    frozen = {'U75': base}
    stats, orders, parity, month_stats, paths = [], [], [], [], []
    for bps, lag in [(15, 0), (30, 0), (15, 1), (30, 1)]:
        standard = (bps, lag) == (15, 0)
        methods = ['U75', 'MOMENTUM_2020']
        if standard:
            methods.append('CONTROLLO_U89')
        pair_nav = {}
        for method in methods:
            if standard and method != 'U75':
                cal = calendar.copy()
                if method == 'CONTROLLO_U89':
                    cal.loc[cal.index < '2022-01-01', 'MOMENTO'] = np.nan
                handler = WeightRule(base, dates, raw['tickers'], cal, 'MOMENTO', None)
            else:
                weights = frozen[method]
                if lag:
                    weights = np.vstack([weights[:1], weights[:-1]])
                handler = core47.FrozenCore(weights)
            result = core(study, ctx, market, handler, bps, lag)
            path, ledger = apply_reserve(market, ctx, result, reference.index, bps, reserve)
            assert path.index.equals(reference.index)
            assert path.index[-1] == pd.Timestamp('2026-11-13') and path.iloc[0] == 10000
            np.testing.assert_allclose(ledger.fee, 1 + abs(ledger.signed_notional)*bps/10000)
            if standard and method in ('U75', 'CONTROLLO_U89'):
                truth = reference
                if method == 'CONTROLLO_U89':
                    old = pd.read_csv(PROJECT / f'u89/risultati/PESI_NATIVI_NAV_{market}.csv.gz',
                                      parse_dates=['date'])
                    truth = old.query("method == 'MOMENTO_TUTTE' and bps == 15 and lag == 0").set_index('date').nav
                    assert truth.index.equals(path.index)
                np.testing.assert_allclose(path, truth, atol=2e-6, rtol=0)
                parity.append(dict(market=market, method=method, days=len(path),
                                   max_abs_nav_error=(path-truth).abs().max()))
            if method == 'CONTROLLO_U89':
                continue
            if standard and method == 'MOMENTUM_2020':
                frozen[method] = handler.tape
                changed = np.any(np.abs(handler.tape-base) > 1e-10, axis=1)
                daily_changed = pd.Series(changed, index=dates).loc[:path.index[-1]]
                cycle = pd.Series(calendar.index, index=calendar.index).reindex(daily_changed.index, method='ffill')
                calendar['days_with_new_weights'] = daily_changed.groupby(cycle).sum().reindex(calendar.index, fill_value=0)
            tags = dict(market=market, method=method, bps=bps, lag=lag)
            pair_nav[method] = path
            paths.append(path.rename('nav').rename_axis('date').reset_index().assign(**tags))
            orders.append(ledger.assign(**tags))
            split = path.loc['2022':].index[0]
            spans = {'completo': path, '2020-21': path.loc[:split], 'dal_2022': path.loc[split:]}
            for period, series in spans.items():
                cagr, maxdd = metrics(series)
                stats.append(dict(**tags, period=period, start=series.index[0], end=series.index[-1],
                                  initial=series.iloc[0], terminal=series.iloc[-1], cagr=cagr, maxdd=maxdd))
        monthly = pd.DataFrame(pair_nav).loc[calendar.index].pct_change().dropna()
        diff = monthly.MOMENTUM_2020-monthly.U75
        low, high = interval(diff)
        month_stats.append(dict(market=market, bps=bps, lag=lag, cycles=len(diff), mean=diff.mean(),
                                lo=low, hi=high, improved=(diff>1e-10).sum(),
                                worsened=(diff< -1e-10).sum()))
    save(calendar.rename_axis('date').reset_index(), f'SEGNALI_{market}.csv')
    save(pd.DataFrame(stats), f'METRICHE_{market}.csv')
    save(pd.DataFrame(parity), f'PARITA_{market}.csv')
    save(pd.DataFrame(month_stats), f'INTERVALLI_{market}.csv')
    save(pd.concat(paths, ignore_index=True), f'NAV_{market}.csv.gz')
    save(pd.concat(orders, ignore_index=True), f'ORDINI_{market}.csv.gz')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('quotes', 'root', 'inputs', 'cache'):
        parser.add_argument(name, type=Path)
    parser.add_argument('market', choices=('USA', 'EU', 'TR'))
    args = parser.parse_args()
    OUT.mkdir(exist_ok=True)
    run(args.quotes.resolve(), args.root.resolve(), args.inputs.resolve(), args.cache.resolve(), args.market)
