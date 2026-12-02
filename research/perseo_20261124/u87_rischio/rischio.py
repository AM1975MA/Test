"""Simula il dimensionamento settimanale del NAV U75 con costi aggregati U74."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'u74'))
from studio import Case, INITIAL, account, stats

INPUT = HERE.parent / 'u86' / 'results' / 'BASE_U75.csv.gz'
INPUT_SHA = '1d9a342982fe22d8c2890beeab83b9523d95c796f4c328bad1cd40bbbcfff040'
MARKETS = ('USA', 'EU', 'TR')
METHODS = ('U75', 'SETTIMANALE', 'MENSILE', 'BUDGET_PASSATO')
WINDOWS = {'INTERO': '2020-01-01', 'DAL_2024': '2024-01-01'}
CUTS = ('2022-10-17', '2023-06-15', '2025-02-04')


def first_dates(index, frequency):
    return index[~index.to_period(frequency).duplicated()]


def decisions(nav, vol, method, weekly_weights=None):
    frequency = 'W-SUN' if method == 'SETTIMANALE' else 'M'
    dates = first_dates(nav.index, frequency)
    history = pd.Series(nav.index, index=nav.index).shift(1)
    if method == 'BUDGET_PASSATO':
        estimate = weekly_weights.rolling(63).mean().shift()
        wanted = estimate.clip(0, 1)
    else:
        estimate = vol
        wanted = (.15 / vol).clip(upper=1)
    rows = []
    previous = 1.
    for date in dates:
        target = wanted.at[date]
        if method == 'BUDGET_PASSATO':
            # A 100%-to-100% instruction produces no useful trade (the U74 engine
            # would otherwise sell a small amount simply to pay its own ticket).
            order = pd.notna(target) and not (target >= 1.-1e-12 and previous == 1.)
        else:
            order = pd.notna(target) and abs(target - previous) >= .10
        rows.append((date, history.at[date], estimate.at[date], target, previous, order))
        if order:
            previous = target
    return pd.DataFrame(rows, columns=['date', 'known', 'estimate', 'wanted', 'prior_target', 'order']).set_index('date')


def simulate(prices, instructions, bps, lag):
    selected = instructions.loc[instructions.order]
    locations = prices.index.get_indexer(selected.index) + lag
    rules = {prices.index[i]: (row.wanted, row.known, np.nan, np.nan)
             for i, row in zip(locations, selected.itertuples()) if i < len(prices)}
    ledger = account(prices, rules, Case('dimensionamento', bps=bps, tickets=2 * bps / 15))
    # Independent portfolio identities at every opening. Today's mark uses yesterday's
    # units. Today's trade only affects post-trade wealth and subsequent openings.
    np.testing.assert_allclose(ledger.pre.iloc[1:], (ledger.cash.shift() + ledger.units.shift() * prices).iloc[1:], rtol=2e-13)
    fees = 2 * bps / 15 + ledger.trade.abs() * bps / 10_000
    traded = ledger.fee.gt(0)
    assert (ledger.loc[traded, 'known'] < ledger.index[traded]).all()
    np.testing.assert_allclose(ledger.loc[traded, 'fee'], fees[traded], atol=1e-10)
    np.testing.assert_allclose(ledger.post, ledger.pre - ledger.fee, rtol=2e-13)
    np.testing.assert_allclose(ledger.loc[traded, 'exposure'], ledger.loc[traded, 'target'], atol=1e-13)
    assert ledger.exposure.between(-1e-12, 1+1e-12).all() and (ledger.cash >= -1e-7).all()
    return ledger


@dataclass
class Experiment:
    decisions: dict
    accounts: dict


def experiment(group):
    signal_prices = group[15]
    vol = np.log(signal_prices).diff().rolling(21).std(ddof=1).shift() * np.sqrt(252)
    weekly = decisions(signal_prices, vol, 'SETTIMANALE')
    reference_week = simulate(signal_prices, weekly, 15, 0)
    schedules = {'SETTIMANALE': weekly, 'MENSILE': decisions(signal_prices, vol, 'MENSILE'),
                 'BUDGET_PASSATO': decisions(signal_prices, vol, 'BUDGET_PASSATO', reference_week.exposure)}
    schedules['U75'] = weekly.iloc[:0].copy()
    accounts = {}
    for method in METHODS:
        for bps in (15, 30):
            for lag in (0, 1):
                book = reference_week if (method, bps, lag) == ('SETTIMANALE', 15, 0) else simulate(group[bps], schedules[method], bps, lag)
                if method == 'U75':
                    np.testing.assert_allclose(book.pre, group[bps] * (INITIAL / group[bps].iat[0]), rtol=2e-13)
                accounts[method, bps, lag] = book
    return Experiment(schedules, accounts)


def check_prefix(full, part, cut):
    checks = []
    for method, series in full.decisions.items():
        pd.testing.assert_frame_equal(series.loc[:cut], part.decisions[method], check_exact=True)
    for (method, bps, lag), book in full.accounts.items():
        prior = part.accounts[method,bps,lag]
        current = book.loc[prior.index]
        pd.testing.assert_frame_equal(current, prior, check_exact=True)
        checks.append(dict(method=method, bps=bps, lag=lag, cutoff=cut, sessions=len(prior),
                           orders=int(prior.fee.gt(0).sum()), max_nav_error=(current.pre-prior.pre).abs().max()))
    return checks


def measure(book, parent, window):
    sample = book.loc[WINDOWS[window]:]
    held = sample.iloc[:-1]
    years = (sample.index[-1]-sample.index[0]).days / 365.25
    s = stats(sample.pre)
    ref = stats(parent.pre.loc[sample.index])
    equity = sample.pre
    at_parent_trough = equity.at[ref['trough']]
    dd_parent_interval = at_parent_trough / equity.at[ref['peak']] - 1
    dd_at_parent_trough = at_parent_trough / equity.loc[:ref['trough']].max() - 1
    return dict(**s, start=sample.index[0], end=sample.index[-1], sessions=len(sample),
                exposure=held.exposure.mean(), vol=np.log(equity).diff().std() * np.sqrt(252),
                turnover_pa=(held.trade.abs()/held.pre).sum()/years, orders=int(held.fee.gt(0).sum()),
                overlay_fees=held.fee.sum(), parent_peak=ref['peak'], parent_trough=ref['trough'],
                return_parent_interval=dd_parent_interval, drawdown_at_parent_trough=dd_at_parent_trough)


def differences(frame):
    id_cols = ['market','bps','lag','window']
    refs = frame.loc[frame.method == 'U75', id_cols + ['cagr','maxdd','exposure']]
    linked = frame.merge(refs, on=id_cols, suffixes=('', '_U75'), validate='many_to_one')
    linked['delta_cagr_pp'] = 100 * (linked.cagr - linked.cagr_U75)
    linked['dd_saved_pp'] = 100 * (linked.maxdd - linked.maxdd_U75)
    linked['cagr_cost_per_dd_saved'] = -linked.delta_cagr_pp.div(linked.dd_saved_pp.where(linked.dd_saved_pp > 1e-10))
    comparisons = []
    weekly = linked[linked.method == 'SETTIMANALE']
    for other in ('U75', 'MENSILE', 'BUDGET_PASSATO'):
        right = frame.loc[frame.method == other, id_cols + ['cagr', 'maxdd','exposure']]
        diff = weekly.merge(right, on=id_cols, suffixes=('', '_ref'), validate='one_to_one')
        for field in ('cagr', 'maxdd', 'exposure'):
            diff['weekly_minus_ref_' + field + '_pp'] = 100 * (diff[field] - diff[field+'_ref'])
        keys = ['weekly_minus_ref_' + field + '_pp' for field in ('cagr','maxdd','exposure')]
        comparisons.append(diff[id_cols + keys].assign(ref=other))
    return linked, pd.concat(comparisons, ignore_index=True)


def intervals(monthlies):
    records = []
    for window, start in WINDOWS.items():
        matrix = pd.concat(monthlies, axis=1).sort_index().loc[pd.Period(start, freq='M'):].dropna()
        n = len(matrix)
        assert n == (82 if window == 'INTERO' else 34)
        rng = np.random.default_rng(8701)
        block = 6
        starts = rng.integers(0,n,(10_000,(n+block-1)//block))
        draw = ((starts[:,:,None] + np.arange(block))%n).reshape(len(starts),-1)[:,:n]
        for market in MARKETS:
            y = matrix[market,'SETTIMANALE'].to_numpy()
            for ref in ('U75','MENSILE','BUDGET_PASSATO'):
                x = matrix[market,ref].to_numpy()
                differences = np.exp(12*y[draw].mean(axis=1))-np.exp(12*x[draw].mean(axis=1))
                records.append(dict(window=window, market=market, ref=ref, months=n, block_months=block,
                                    delta_annualized_pp=100*(np.exp(12*y.mean())-np.exp(12*x.mean())),
                                    low95_pp=100*np.quantile(differences,.025), high95_pp=100*np.quantile(differences,.975)))
    return pd.DataFrame(records)


def save(frame, name):
    compression = {'method':'gzip', 'compresslevel':6, 'mtime':0} if name.endswith('.gz') else None
    frame.to_csv(HERE / name, index=False, float_format='%.13g', compression=compression)


def main():
    assert sha256(INPUT.read_bytes()).hexdigest() == INPUT_SHA
    source = pd.read_csv(INPUT, parse_dates=['date'], float_precision='round_trip')
    curves, signals, orders, metrics, checks, monthlies = [], [], [], [], [], {}
    for market in MARKETS:
        group = source.loc[source.market == market].pivot(index='date',columns='bps',values='nav').sort_index()
        assert group.notna().all().all() and (group > 0).all().all() and group.index.is_unique
        full = experiment(group)
        for cut in CUTS:
            trial = experiment(group.loc[:cut])
            checks.extend(dict(market=market, **x) for x in check_prefix(full, trial, cut))
        for method, rules in full.decisions.items():
            if not rules.empty:
                signals.append(rules.reset_index().assign(market=market, method=method))
        for (method, bps, lag), book in full.accounts.items():
            labels = dict(market=market, method=method, bps=bps, lag=lag)
            curves.append(book[['pre','exposure']].reset_index().assign(**labels))
            orders.append(book.loc[book.fee.gt(0), ['known','u44','pre','post','target','trade','fee','units','cash']].reset_index().assign(**labels))
            parent = full.accounts['U75',bps,lag]
            for window in WINDOWS:
                metrics.append(dict(**labels,window=window,**measure(book,parent,window)))
            if (bps, lag) == (15,0):
                first = np.log(book.pre.groupby(book.index.to_period('M')).first())
                monthlies[market,method] = first.shift(-1)-first
    summary, comparisons = differences(pd.DataFrame(metrics))
    save(summary, 'SINTESI.csv')
    save(comparisons, 'CONFRONTI.csv')
    save(intervals(monthlies), 'INTERVALLI.csv')
    save(pd.concat(signals,ignore_index=True), 'DECISIONI.csv.gz')
    save(pd.concat(orders,ignore_index=True).rename(columns={'u44':'nav_u75'}), 'ORDINI.csv.gz')
    save(pd.concat(curves,ignore_index=True).rename(columns={'pre':'nav'}), 'NAV.csv.gz')
    save(pd.DataFrame(checks), 'AUDIT.csv')


if __name__ == '__main__':
    main()
