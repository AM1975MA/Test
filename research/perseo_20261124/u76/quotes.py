"""Load instrument bars with separate information sets for opening and closing."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
START = pd.Timestamp('2020-01-02')
END = pd.Timestamp('2026-11-13')
JOIN = pd.Timestamp('2026-07-01')
INPUTS = Path('inputs')


def archive(name):
    match, = INPUTS.rglob(name)
    return ZipFile(match)


def convert_bars(frame, initial_factor):
    """Opening uses raw open and scale fixed before the day. Close updates scale."""
    f = frame.rename(columns=str.lower)
    raw = f['open']
    factor = f['adj_close'].div(f['close']).where(f['close'].gt(0))
    scale = factor.where(factor.gt(0) & np.isfinite(factor)).ffill().shift().fillna(initial_factor)
    result = pd.DataFrame(index=f.index)
    result['O'] = (raw * scale).where(raw.gt(0))
    result['C'] = f['adj_close'].where(f['close'].gt(0) & f['adj_close'].gt(0))
    result['L'] = (f.low * scale).where(f.low.gt(0) & f.low.le(raw * 1.000001))
    return result.replace([np.inf, -np.inf], np.nan)


def quote_frame(z, name):
    return pd.read_csv(z.open(name), compression='gzip' if name.endswith('.gz') else None,
                       parse_dates=['date'], index_col='date').sort_index()


def build_bars(market, dates, names):
    fn = 'TR1846_OHLCV.npz' if market == 'TR' else ('USA149' if market == 'USA' else 'EU165')+'_ORIGINAL_STATE.npz'
    source = 'PERSEO_U19_DATI_COMPLETI.zip' if market == 'TR' else 'PERSEO_U19_CODICE_RISULTATI.zip'
    with archive(source) as z:
        path, = [n for n in z.namelist() if n.endswith('/'+fn)]
        with np.load(BytesIO(z.read(path))) as data:
            hist_dates = pd.DatetimeIndex(data['dates'])
            if market != 'TR':
                old_levels = {k: pd.DataFrame(data[k][:, :len(names)], index=hist_dates, columns=names)
                              for k in ('O', 'C', 'L')}
                assert list(data['tickers'][:len(names)]) == list(names)
                if 'low_observed' in data:
                    old_levels['L'] = old_levels['L'].where(data['low_observed'][:, :len(names)])
        if market != 'TR':
            for key, label in [('O','OPEN'),('C','CLOSE')]:
                member, = [n for n in z.namelist() if n.endswith('/'+market+'_'+label+'.pkl')]
                raw = pd.read_pickle(z.open(member)).reindex(index=hist_dates, columns=names)
                # The mask is specific to the field and the stored level is archive-adjusted.
                old_levels[key] = old_levels[key].where(raw.gt(0))
    calendar = hist_dates[hist_dates < START].append(dates)
    panels = {k: pd.DataFrame(np.nan, index=calendar, columns=names) for k in 'OCL'}
    if market == 'TR':
        lookup = pd.read_csv(PROJECT/'u59/results/RACCORDO_ISIN.csv.gz').set_index('isin')
        with archive('OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip') as z:
            for t in names:
                f = quote_frame(z, 'OLC108/data/prices/'+lookup.at[t,'symbol']+'.csv.gz')
                # Use one vendor history throughout, so no scale fitted across the test boundary.
                bars = convert_bars(f, 1.)
                # Volume is known at the close. It never gates an opening fill or a stop.
                bars['C'] = bars.C.where(f.volume.gt(0) & f.observed)
                for k in panels:
                    panels[k][t] = bars[k].reindex(calendar)
        return panels

    for k in panels:
        panels[k].loc[hist_dates] = old_levels[k].values
    if market == 'EU':
        ext = pd.read_csv(next(INPUTS.rglob('PERSEO_U56_OHLC_*.csv')), parse_dates=['date'])
    else:
        ext = pd.read_csv(Path('review_src/PERSEO_U35/new_quotes/MASSIVE_OHLC_USA.csv'),
                          parse_dates=['date']).rename(columns={'o':'open','c':'close','l':'low'})
    ext_groups = {t:g.set_index('date').sort_index() for t,g in ext.groupby('ticker')}
    with archive('OLC100_20261112_SOURCE_FINAL.zip') as bars, archive('OLC100_CAPTURE_RECHECK_20261112.zip') as anchors:
        for t in names:
            key = market+'_'+t+'.csv'
            a = quote_frame(anchors,'overlap/'+key)
            a = a.loc[:JOIN]
            known_ratio = old_levels['C'][t].reindex(a.index) / a.adj_close
            known_ratio = known_ratio.replace([np.inf,-np.inf],np.nan).dropna()
            if known_ratio.empty:
                continue
            scale = known_ratio.iloc[-1]
            first = (a.adj_close / a.Close).dropna().iloc[-1]
            f = quote_frame(bars,'quotes/'+key)
            part = convert_bars(f,first) * scale
            common = calendar.intersection(part.index)
            for k in panels:
                panels[k].loc[common,t] = part.loc[common,k]
            if t not in ext_groups:
                continue
            e = ext_groups[t]
            past = e.loc[:f.index.max()]
            ratios = panels['C'][t].reindex(past.index) / past.close
            ratios = ratios.replace([np.inf,-np.inf],np.nan).dropna()
            if ratios.empty:
                continue
            d = dates[-1]
            if d in e.index:
                # The final observation is a valuation at the open. No terminal-day close is needed.
                op = e.at[d,'open']
                if np.isfinite(op) and op>0:
                    panels['O'].at[d,t] = op * ratios.iloc[-1]
    return panels
