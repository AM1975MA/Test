"""Controlli indipendenti leggendo solo i file CSV pubblicati e i genitori."""
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
KEY = ['market', 'method', 'bps', 'lag']


def main():
    daily = pd.read_csv(HERE / 'NAV.csv.gz', parse_dates=['date'])
    source = pd.read_csv(HERE.parent / 'u86/results/BASE_U75.csv.gz', parse_dates=['date']).set_index(['market', 'bps', 'date']).sort_index().nav
    official = pd.read_csv(HERE.parent / 'u75/SINTESI.csv').query('method == "CONFERMA" and window == "INTERO"').set_index(['market','case'])
    totals = pd.read_csv(HERE / 'SINTESI.csv').set_index(KEY+['window']).sort_index()
    orders = pd.read_csv(HERE / 'ORDINI.csv.gz', parse_dates=['date','known'])
    signals = pd.read_csv(HERE / 'DECISIONI.csv.gz', parse_dates=['date','known'])
    audit = pd.read_csv(HERE / 'AUDIT.csv')
    assert len(totals) == 96 and len(audit) == 144 and audit.max_nav_error.max() == 0
    assert len(daily.groupby(KEY)) == 48
    for key, frame in daily.groupby(KEY):
        market, method, cost, lag = key
        fund = frame.set_index('date').sort_index()
        assert fund.index.is_unique and (fund.nav > 0).all()
        parent = source.loc[market,cost].reindex(fund.index)
        assert parent.notna().all()
        trades = orders.loc[(orders.market == market) & (orders.method == method) & (orders.bps == cost) & (orders.lag == lag)].set_index('date')
        assert (trades.index > trades.known).all() and trades.index.is_unique
        charges = trades.fee.reindex(fund.index, fill_value=0)
        growth = parent.shift(-1)/parent-1
        after = (fund.nav - charges) * (1 + fund.exposure * growth)
        np.testing.assert_allclose(fund.nav.iloc[1:].to_numpy(), after.iloc[:-1].to_numpy(), rtol=2e-12)
        if method == 'U75':
            np.testing.assert_allclose(parent, fund.nav, rtol=1e-12)
            if cost == 15:
                origin = pd.read_csv(HERE.parent / f'u75/NAV_{market}.csv.gz', parse_dates=['date']).query('method=="CONFERMA"').set_index('date').nav
                pd.testing.assert_index_equal(origin.index, fund.index)
                np.testing.assert_allclose(fund.nav, origin, rtol=1e-11)
            baseline = official.loc[market, 'BASE' if cost==15 else 'DOPPIO']
            np.testing.assert_allclose(totals.loc[(*key,'INTERO'), ['cagr','maxdd']].to_numpy(dtype=float), [baseline.cagr, baseline.maxdd], atol=2e-12)
        else:
            instructions = signals.loc[(signals.market==market) & (signals.method==method) & signals.order]
            index = fund.index.get_indexer(instructions.date) + lag
            keep = index < len(fund)
            np.testing.assert_array_equal(fund.index[index[keep]], trades.index)
            np.testing.assert_allclose(instructions.loc[keep,'wanted'], trades.target, atol=1e-12)
            np.testing.assert_array_equal(instructions.loc[keep,'known'],trades.known)
        for period, start in [('INTERO','2020'),('DAL_2024','2024')]:
            s=fund.loc[start:]
            row=totals.loc[(*key, period)]
            annual=(s.nav.iat[-1]/s.nav.iat[0])**(365.25 / (s.index[-1]-s.index[0]).days)-1
            draw=np.min(s.nav.to_numpy()/np.maximum.accumulate(s.nav.to_numpy())-1)
            in_window=trades[(trades.index>=s.index[0])&(trades.index<s.index[-1])]
            assert len(in_window)==row.orders
            np.testing.assert_allclose([annual,draw,s.exposure.iloc[:-1].mean(),in_window.fee.sum()],
                                       [row.cagr,row.maxdd,row.exposure,row.overlay_fees],rtol=2e-11,atol=2e-12)
    print(f'{len(daily):,} saldi giornalieri, {len(orders):,} ordini, {len(totals)} riepiloghi e {len(audit)} verifiche di prefisso coerenti.')


if __name__ == '__main__':
    main()
