"""Ricostruisce le NAV dai soli ordini, dalle commissioni e dai prezzi di apertura."""
import argparse
from pathlib import Path
import pickle

import numpy as np
import pandas as pd


def verify(cache, market, results):
    with (cache / (market + '.pkl')).open('rb') as stream:
        raw, dates, *_ = pickle.load(stream)
    orders = pd.read_csv(results / f'ORDINI_{market}.csv.gz', parse_dates=['date'])
    paths = pd.read_csv(results / f'NAV_{market}.csv.gz', parse_dates=['date'])
    assert orders.opening_observed.all()
    audits = []
    for (method, bps, lag), ledger in orders.groupby(['method', 'bps', 'lag']):
        nav = paths.query('method == @method and bps == @bps and lag == @lag').set_index('date').nav
        assert nav.index.is_unique and nav.index.is_monotonic_increasing
        assert ledger.date.isin(nav.index[:-1]).all()
        units = ledger.assign(units=ledger.signed_notional / ledger.price).pivot_table(
            index='date', columns='ticker', values='units', aggfunc='sum')
        positions = units.reindex(nav.index).fillna(0.).cumsum().shift(1, fill_value=0.)
        tickers = pd.Index(raw['tickers']).get_indexer(positions.columns)
        assert (tickers >= 0).all()
        marks = pd.DataFrame(raw['O'][:, tickers], index=dates, columns=positions.columns).loc[nav.index]
        assert ((positions.abs() < 1e-7) | np.isfinite(marks)).all().all()
        paid = ledger.signed_notional + 1 + ledger.signed_notional.abs() * bps / 10000
        outflows = paid.groupby(ledger.date).sum().reindex(nav.index, fill_value=0)
        before = 10000. - outflows.cumsum().shift(1, fill_value=0.)
        rebuilt = before + (positions * marks).sum(axis=1)
        np.testing.assert_allclose(rebuilt, nav, rtol=0., atol=0.00005)
        audits.append(dict(market=market, method=method, bps=bps, lag=lag, orders=len(ledger),
                           days=len(nav), max_abs_error=(rebuilt-nav).abs().max()))
    return audits


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cache', type=Path)
    args = parser.parse_args()
    folder = Path(__file__).resolve().parent / 'risultati'
    rows = []
    for market in ('USA', 'EU', 'TR'):
        rows.extend(verify(args.cache, market, folder))
    pd.DataFrame(rows).to_csv(folder / 'VERIFICA_ORDINI.csv', index=False)
