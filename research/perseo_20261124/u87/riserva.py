"""Perseo U87. Revisione della riserva su prezzi locali osservati prima dell'ordine."""
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT / 'u75'))
import conti
from studio import stats

MARKETS = ('USA', 'EU', 'TR')
METHODS = ('U75', 'settimanale', 'mensile', 'cash_stesse_date')
WINDOWS = {'intero': (None, None), '2020_23': (None, '2023-12-31'),
           'dal_2024': ('2024-01-01', None), 'luglio_2026': ('2026-07-01', None)}


def decisions(core, benchmark, frequency, delay):
    """Returns a dated instruction only at a change of state. All comparisons use past opens."""
    prices = pd.concat([core.rename('core'), benchmark.rename('broad')], axis=1)
    fast = prices.pct_change(5, fill_method=None).shift()
    slow = prices.pct_change(20, fill_method=None).shift()
    available = fast.notna().all(axis=1) & slow.notna().all(axis=1)
    periods = core.index.to_period('W-SUN' if frequency == 'settimanale' else 'M')
    checks = np.flatnonzero(~periods.duplicated())
    state = 'piena'
    schedule, rows = {}, []
    for i in checks:
        if i == 0:
            continue
        date = core.index[i]
        previous = state
        if available.iat[i]:
            reserve = 'indice' if slow.broad.iat[i] > 0 else 'cash'
            fast_ref = fast.broad.iat[i] if reserve == 'indice' else 0.
            slow_ref = slow.broad.iat[i] if reserve == 'indice' else 0.
            weak = slow.core.iat[i] < 0 and slow.core.iat[i] < slow_ref and fast.core.iat[i] < fast_ref
            bounce = fast.core.iat[i] > 0 and fast.core.iat[i] > fast_ref
            if previous == 'piena':
                state = reserve if weak else 'piena'
            else:
                state = 'piena' if bounce else reserve
        execution = core.index[i + delay] if i + delay < len(core) else pd.NaT
        if previous != state and pd.notna(execution):
            schedule[execution] = core.index[i-1], state
        rows.append((date, core.index[i-1], bool(available.iat[i]), state,
                     fast.core.iat[i], slow.core.iat[i], fast.broad.iat[i], slow.broad.iat[i]))
    columns = ['opening', 'known', 'valid', 'state', 'core5', 'core20', 'broad5', 'broad20']
    return schedule, pd.DataFrame(rows, columns=columns)


def combine(monthly, overlay, cash_only=False):
    parent, state, schedule = conti.FULL, 'piena', {}
    for date in sorted(monthly.keys() | overlay.keys()):
        known = []
        if date in monthly:
            cutoff, parent = monthly[date]
            known.append(cutoff)
        if date in overlay:
            cutoff, state = overlay[date]
            known.append(cutoff)
        core, broad = parent
        if state != 'piena':
            core *= .5
            if state == 'indice' and not cash_only:
                broad += core
        schedule[date] = (max(known), (core, broad))
    return schedule


def attribution(book, base):
    """Daily additive difference in simple returns. Currency legs use posttrade quantities/pretrade wealth."""
    factors = pd.DataFrame(index=book.index)
    for key, price, units in [('core', 'u44', 'u44_units'), ('benchmark', 'broad_open', 'benchmark_units')]:
        price_return = book[price].pct_change().shift(-1)
        weight_delta = (book[units]/book.nav - base[units]/base.nav) * book[price]
        component = weight_delta * price_return
        if key == 'core':
            factors['core_down'] = component.where(price_return < 0, 0.)
            factors['core_up'] = component.where(price_return >= 0, 0.)
        else:
            factors[key] = component
    factors['cost'] = base.fee/base.nav-book.fee/book.nav
    delta = (book.nav.pct_change() - base.nav.pct_change()).shift(-1)
    factors = factors.iloc[:-1].copy()
    np.testing.assert_allclose(factors.sum(axis=1), delta.iloc[:-1], atol=2e-12)
    return factors


def inference(books, calendar):
    monthly = {}
    for (market, method), book in books.items():
        cycles = calendar[calendar.market == market].sort_values('start')
        assert len(cycles) == 82
        a = book.nav.loc[cycles.start].to_numpy()
        b = book.nav.loc[cycles.end].to_numpy()
        monthly[market, method] = np.log(b/a)
    rng = np.random.default_rng(8701)
    starts = rng.integers(0, 82, size=(5000, 14))
    indices = ((starts[:, :, None]+np.arange(6))%82).reshape(5000, -1)[:, :82]
    scale = 365.25 / (calendar.end.max()-calendar.start.min()).days
    rows = []
    for market in MARKETS:
        for method, control in [('settimanale','U75'), ('settimanale','mensile'),
                                ('settimanale','cash_stesse_date'), ('mensile','U75')]:
            def growth(x):
                return np.expm1(x.sum(axis=-1)*scale)
            primary, ref = monthly[market, method], monthly[market, control]
            estimate = growth(primary) - growth(ref)
            dist = growth(primary[indices]) - growth(ref[indices])
            lo, hi = np.quantile(dist, [.025, .975])
            rows.append(dict(market=market, method=method, control=control, cycles=82,
                             delta_cagr=estimate, lo95=lo, hi95=hi))
    return pd.DataFrame(rows)


def run():
    source = PROJECT/'u86/results'
    parent = pd.read_csv(source/'BASE_U75.csv.gz', parse_dates=['date'])
    inputs = pd.read_csv(source/'BASE_RISERVA.csv.gz', parse_dates=['date'])
    signals = pd.read_csv(PROJECT/'u75/SEGNALI.csv', parse_dates=['date', 'known'])
    cycles = pd.read_csv(PROJECT/'u73/confronto_completo/MESI.csv', parse_dates=['start', 'end']).query("model == 'U44'")
    named_books, summaries, logs, executions, paths, attrs, audit = {}, [], [], [], [], [], []
    for market in MARKETS:
        reference = inputs.query('market == @market and bps == 15').set_index('date').sort_index()
        cut = pd.Timestamp('2023-06-15')
        for bps in (15, 30):
            local = inputs.query('market == @market and bps == @bps').set_index('date').sort_index()
            dates = local.index
            case = conti.Scenario('U87', bps, 0)
            plan = conti.planned(signals.query('market == @market and bps == @bps'), dates, 'CONFERMA', 0)
            base = conti.simulate(local.core, local.benchmark, plan, case)
            expected = parent.query('market == @market and bps == @bps').set_index('date').nav.reindex(dates)
            np.testing.assert_allclose(base.nav, expected, rtol=2e-12)
            for delay in (0, 1):
                for method in METHODS:
                    frequency = 'mensile' if method == 'mensile' else 'settimanale'
                    overlay, checks = decisions(reference.core, reference.benchmark, frequency, delay)
                    dates_short = dates[dates <= cut]
                    short = reference.loc[dates_short]
                    short_overlay, short_checks = decisions(short.core, short.benchmark, frequency, delay)
                    pd.testing.assert_frame_equal(short_checks, checks.loc[checks.opening <= cut].reset_index(drop=True))
                    assert short_overlay == {k:v for k,v in overlay.items() if k <= cut}
                    if method == 'U75':
                        overlay, short_overlay = {}, {}
                    rules = combine(plan, overlay, method == 'cash_stesse_date')
                    short_rules = combine({k:v for k,v in plan.items() if k<=cut}, short_overlay, method=='cash_stesse_date')
                    result = conti.simulate(local.core, local.benchmark, rules, case)
                    partial = conti.simulate(local.core.loc[:cut], local.benchmark.loc[:cut], short_rules, case)
                    diff = (result.nav.loc[dates_short]-partial.nav).abs().max()
                    assert diff < 1e-8
                    pd.testing.assert_frame_equal(result.loc[dates_short], partial)
                    tags = dict(market=market, method=method, bps=bps, delay=delay)
                    audit.append(dict(**tags, prefix_n=len(partial), prefix_nav_error=diff,
                                      base_error=(base.nav-expected).abs().max(), holidays_deferred=int(result.deferred.sum())))
                    if bps==15 and delay==0:
                        named_books[market, method]=result
                        if method in ('settimanale','mensile'):
                            logs.append(checks.assign(market=market, frequency=frequency))
                        paths.append(result.nav.rename('nav').reset_index().assign(market=market, method=method))
                    trades = result.loc[result.fee.gt(0), ['known','turn_u44','turn_benchmark','fee','target','target_benchmark']]
                    executions.append(trades.reset_index().assign(**tags))
                    contrib = attribution(result, base)
                    for window, (start, end) in WINDOWS.items():
                        sub = result.loc[start:end]
                        ss = base.loc[sub.index]
                        periods = sub.index[:-1]
                        a = contrib.loc[periods].sum()
                        attrs.append(dict(**tags, window=window, **a.to_dict()))
                        stat = stats(sub.nav)
                        benchmark = stats(ss.nav)
                        eq = sub.u44_units*sub.u44/sub.post
                        bd = sub.benchmark_units*sub.broad_open/sub.post
                        summaries.append(dict(**tags, window=window, **stat,
                                          delta_cagr=stat['cagr']-benchmark['cagr'], delta_dd=stat['maxdd']-benchmark['maxdd'],
                                          operations=((sub.turn_u44!=0).sum()+(sub.turn_benchmark!=0).sum()),
                                          fees=sub.fee.sum(), avg_core=eq.iloc[:-1].mean(), avg_broad=bd.iloc[:-1].mean()))
    outputs = {'SINTESI.csv':pd.DataFrame(summaries), 'SEGNALI.csv':pd.concat(logs),
               'ORDINI.csv.gz':pd.concat(executions), 'NAV.csv.gz':pd.concat(paths),
               'ATTRIBUZIONE.csv':pd.DataFrame(attrs), 'AUDIT.csv':pd.DataFrame(audit),
               'INTERVALLI.csv':inference(named_books, cycles)}
    for name, data in outputs.items():
        method = {'method':'gzip', 'mtime':0} if name.endswith('.gz') else None
        data.to_csv(HERE/name, index=False, float_format='%.12g', compression=method)


if __name__ == '__main__':
    run()
