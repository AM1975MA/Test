"""Perseo U87. Segnale settimanale dalla pendenza VIX/VIX3M."""
import argparse
import hashlib
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
sys.path.insert(0, str(PARENT/'u74'))
from studio import Case, account, stats, verify_balances

RAW_HASH = '0f47af693f32aa0ccf8026f1f46bdfa61e2576215871a6ed8ffab77371ba3b13'
END = pd.Timestamp('2026-11-13')
START = pd.Timestamp('2020-01-02')
MARKETS = ['USA', 'EU', 'TR']
MODES = ['U75', 'VIX_settimana', 'VIX_mese', 'VIX_ritardo_settimana', 'prezzo_settimana', 'VIX_sedute_comuni']
PERIODS = {'intero': (None, None), 'dal_2022': ('2022-01-01', None), 'dal_2024': ('2024-01-01', None),
           'lug26': ('2026-07-01', None)}


def write(frame, name):
    compression = {'method':'gzip', 'mtime':0} if name.endswith('.gz') else None
    frame.to_csv(HERE/name, index=False, float_format='%.13g', compression=compression)


def states_from_source(archive):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != RAW_HASH:
        raise ValueError('Archivio Cboe diverso dallo snapshot del 16 novembre 2026')
    with ZipFile(archive) as source:
        def close(name):
            table = pd.read_csv(source.open('data/raw/'+name+'_History.csv'))
            table.index = pd.to_datetime(table.DATE, format='%m/%d/%Y')
            assert table.index.is_unique and table.index.is_monotonic_increasing
            return table.CLOSE.loc['2019-12-01':END]
        v1, v3 = close('VIX'), close('VIX3M')
    # Union of source dates keeps an explicitly missing maturity visible.
    observations = pd.concat([v1.rename('short'), v3.rename('long')], axis=1)
    complete = observations.gt(0).all(axis=1)
    inversion = (observations['short'] > observations['long']).where(complete).astype(float)
    return inversion.rename('inversion').rename_axis('date')


def price_states(bench, dates):
    returns = np.log(bench).diff()
    v21 = returns.rolling(21).std()
    v63 = returns.rolling(63).std()
    condition = (v21 > v63).where(v63.notna() & v21.notna()).astype(float)
    return condition.reindex(dates)


def rules(dates, observed, mode, lag):
    monthly = mode == 'VIX_mese'
    weeks = dates.to_period('M' if monthly else 'W-SUN')
    delayed_week = mode == 'VIX_ritardo_settimana'
    orders = {}
    checks = []
    old = False
    sums = observed.rolling(5, min_periods=5).sum()
    for i in np.flatnonzero(~weeks.duplicated()):
        cutoff = weeks[i].start_time
        if delayed_week:
            cutoff -= pd.Timedelta(weeks=1)
        last = observed.index.searchsorted(cutoff, side='left')-1
        valid = last >= 0 and pd.notna(sums.iat[last]) and (cutoff-observed.index[last]).days <= 7
        state = bool(sums.iat[last] >= 3 and observed.iat[last] == 1) if valid else old
        # When a venue is closed into the new week, retain the previous-week data cutoff.
        if valid and state != old and i + lag < len(dates):
            orders[dates[i + lag]] = (.75 if state else 1., observed.index[last], np.nan, np.nan)
        checks.append((dates[i], observed.index[last] if last>=0 else pd.NaT, valid,
                       sums.iat[last] if valid else np.nan, state))
        old = state
    return orders, pd.DataFrame(checks, columns=['scheduled_open','source_date','valid','inverted_last_5','risk_off'])


def run(archive):
    if archive:
        inversion = states_from_source(archive)
        write(inversion.reset_index(), 'INVERSIONE.csv.gz')
    else:
        inversion = pd.read_csv(HERE/'INVERSIONE.csv.gz', parse_dates=['date']).set_index('date').inversion
    baseline = pd.read_csv(PARENT/'u86/results/BASE_U75.csv.gz', parse_dates=['date'])
    reserves = pd.read_csv(PARENT/'u86/results/BASE_RISERVA.csv.gz', parse_dates=['date'])
    real = price_states(reserves.query("market == 'USA' and bps == 15").set_index('date').benchmark, inversion.index)
    rows, decision_log, trade_log, paths, audits, intervals = [], [], [], [], [], []
    rng = np.random.default_rng(87111)
    starts = rng.integers(0,82,size=(4000,14))
    blocks = ((starts[:,:,None] + np.arange(6))%82).reshape(4000,-1)[:,:82]
    for market in MARKETS:
        for bps, lag in [(15,0), (30,0), (15,1), (30,1)]:
            case = Case('U87',bps=bps,tickets=2*bps/15)
            raw = baseline.query('market == @market and bps == @bps').set_index('date').nav.sort_index()
            assert raw.index[0] == START and raw.index[-1] == END
            for mode in MODES:
                observed = real if mode == 'prezzo_settimana' else inversion
                if mode == 'VIX_sedute_comuni':
                    observed = observed.dropna()
                schedule, checks = rules(raw.index, observed, mode, lag)
                if mode == 'U75':
                    schedule = {}
                book = account(raw, schedule, case)
                verify_balances(raw,book,case)
                if mode == 'U75':
                    np.testing.assert_allclose(book.pre,raw,rtol=1e-12)
                stop = pd.Timestamp('2023-06-15')
                short = raw.loc[:stop]
                prefix_schedule, prefix_checks = rules(short.index, observed.loc[:stop], mode, lag)
                if mode == 'U75':
                    prefix_schedule={}
                pd.testing.assert_frame_equal(prefix_checks, checks.loc[checks.scheduled_open<=stop].reset_index(drop=True))
                prefix = account(short, prefix_schedule, case)
                delta = (book.pre.loc[:stop]-prefix.pre).abs().max()
                np.testing.assert_allclose(book.post.loc[:stop], prefix.post, rtol=0, atol=1e-10)
                tags = dict(market=market, bps=bps, lag=lag, mode=mode)
                audits.append(dict(**tags, n_prefix=len(prefix), nav_error=delta))
                live = book.fee.gt(0)
                trade_log.append(book.loc[live,['known','target','trade','fee','exposure']].reset_index().assign(**tags))
                if bps==15 and lag==0:
                    paths.append(book[['pre','exposure']].reset_index().assign(market=market,mode=mode))
                    if mode!='U75':
                        decision_log.append(checks.assign(market=market,mode=mode))
                    first = ~book.index.to_period('M').duplicated()
                    log_m = np.log(book.pre.loc[first]).diff().dropna().to_numpy()
                    log_base = np.log(raw.loc[first]).diff().dropna().to_numpy()
                    assert len(log_m) == 82
                    years = (book.index[first][-1]-book.index[first][0]).days/365.25
                    d = np.exp(log_m[blocks].sum(axis=1)/years)-np.exp(log_base[blocks].sum(axis=1)/years)
                    lo,hi=np.quantile(d,[.025,.975]); intervals.append(dict(market=market,mode=mode,cycles=82,
                        delta_cagr=np.exp(log_m.sum()/years)-np.exp(log_base.sum()/years),lo95=lo,hi95=hi))
                for window,(start,end) in PERIODS.items():
                    sub = book.loc[start:end]
                    base = raw.loc[sub.index]
                    # At opening E holdings after fees bear the E to E+1 change; normalize by pre-trade NAV E.
                    risk = (sub.units*base/sub.pre).iloc[:-1]
                    perf = base.pct_change().shift(-1).iloc[:-1]
                    avoid = ((risk-1)*perf).where(perf<0,0).sum()
                    miss = ((risk-1)*perf).where(perf>=0,0).sum()
                    cost = -(sub.fee/sub.pre).iloc[:-1].sum()
                    np.testing.assert_allclose(avoid+miss+cost,(sub.pre.pct_change()-base.pct_change()).sum(),atol=1e-10)
                    cur, ref = stats(sub.pre), stats(base)
                    rows.append(dict(**tags, window=window, cagr=cur['cagr'],maxdd=cur['maxdd'],
                         delta_cagr=cur['cagr']-ref['cagr'],delta_dd=cur['maxdd']-ref['maxdd'],
                         orders=int(sub.fee.gt(0).iloc[:-1].sum()),mean_exposure=sub.exposure.iloc[:-1].mean(),
                         sum_avoided=avoid,sum_missed=miss,sum_fees=cost))
    write(pd.DataFrame(rows),'SINTESI.csv')
    write(pd.DataFrame(intervals),'INTERVALLI.csv')
    write(pd.DataFrame(audits),'AUDIT.csv')
    write(pd.concat(trade_log),'ORDINI.csv.gz')
    write(pd.concat(decision_log),'SEGNALI.csv.gz')
    write(pd.concat(paths),'NAV.csv.gz')


if __name__ == '__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--archivio-cboe',type=Path)
    run(parser.parse_args().archivio_cboe)
