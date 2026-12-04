"""Rebuild local OHLCV by active U91 line, with explicit masks and source hashes."""
import argparse
import hashlib
import io
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
MARKETS = ('USA', 'EU', 'TR')
FIELDS = ['open', 'high', 'low', 'close', 'volume']
INPUT = {
    'base': ('EU_Original39_RH50_Checkpoint_20261031.zip', '826d2b03865e58317e6edb4aa920cc309d3fcfa164d3779499a648b1620b98b8'),
    'overlap': ('OLC100_CAPTURE_RECHECK_20261112.zip', '69c9dedb9013e8fb8bf1df94b07c61f8ecdbb0a94a6e663ff75ba1b3738119df'),
    'tail': ('OLC100_20261112_SOURCE_FINAL.zip', '7dd938b0f662998dce7e4d83aec7516d99bd14b72e37a4c1aa8e54675504dfb0'),
    'xetra': ('OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip', 'ab1909b7e58d949615e2c586971bc46906b9fdec00b09ed0429e7a228f234ee5'),
}


def metadata(market):
    catalog = pd.read_csv(PROJECT/'u91/risultati/panieri_attivi.csv.gz').query('market == @market').set_index('ticker')
    if market == 'TR':
        lookup = pd.read_csv(PROJECT/'u64/results/CATALOGO_TR.csv').set_index('isin')
    else:
        lookup = pd.read_csv(PROJECT/'u69/FAMIGLIE.csv').query('market == @market').set_index('ticker')
    catalog['family'] = lookup.family.reindex(catalog.index).fillna(catalog['isin']).fillna(catalog.index.to_series())
    return catalog


def from_csv(arc, key):
    return pd.read_csv(arc.open(key), parse_dates=['date'], index_col='date',
                       compression='gzip' if key.endswith('.gz') else None).sort_index()


def build(inputs, cache):
    cache.mkdir(parents=True, exist_ok=True)
    arcs = {}
    for key, (name, digest) in INPUT.items():
        path, = inputs.rglob(name)
        with path.open('rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == digest, name
        arcs[key] = ZipFile(path)
    checked = np.load(io.BytesIO(arcs['xetra'].read('OLC108/source/data/XETRA_EUR_ETF_ETC.npz')))
    idx = pd.DatetimeIndex(checked['dates'])
    checked_ids = pd.Index(checked['names'])
    open_mask, close_mask = checked['open_observed'], checked['observed']
    additions = pd.read_csv(PROJECT/'u91/fonti/nuovi_usa_ohlc.csv', parse_dates=['date'])
    rotations = pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date'])
    for market in MARKETS:
        series = {}
        catalog = metadata(market)
        for t, row in catalog.iterrows():
            if market == 'USA' and row.origine == 'AGGIUNTO':
                f = additions.loc[additions.ticker.eq(t)].set_index('date').reindex(columns=FIELDS)
            elif market == 'TR' or row.origine == 'AGGIUNTO':
                if row['isin'] not in checked_ids:
                    continue
                j = checked_ids.get_loc(row['isin'])
                raw = from_csv(arcs['xetra'], 'OLC108/data/prices/'+row.symbol+'.csv.gz')
                # The opening level has only the split/dividend scale known at the previous close.
                ratio = raw.adj_close.div(raw.close).where(raw.close.gt(0))
                prior = ratio.ffill().shift(1)
                f = raw[FIELDS].copy()
                f['open'] = (raw.open * prior).where(raw.open.gt(0))
                f[['high','low','close']] = raw[['adj_high','adj_low','adj_close']].to_numpy()
                f.loc[~(raw.observed & raw.volume.gt(0)), ['high','low','close','volume']] = np.nan
                hist = f.index.intersection(idx)
                f.loc[hist[~open_mask[idx.get_indexer(hist),j]],'open'] = np.nan
                f.loc[hist[~close_mask[idx.get_indexer(hist),j]],['close','high','low','volume']] = np.nan
                f = f.loc[f.index >= idx[0]]
            else:
                root = 'eu_original_retest_20261031/'
                prefix = 'raw/_repeat1/' if market=='USA' else 'inputs/eu/source_v4/input/EU165_SPECIALISTS_20261029/prices/'
                past = from_csv(arcs['base'], root+prefix+t+'.csv').rename(columns=str.lower)
                past = past.loc[:'2026-07-01',FIELDS]
                raw = from_csv(arcs['tail'], 'quotes/'+market+'_'+t+'.csv')
                f = raw[['adj_open','adj_high','adj_low','adj_close','Volume']].copy()
                f.columns = FIELDS
                scale = raw.bridge_scale_only
                f[FIELDS[:4]] = f[FIELDS[:4]].mul(scale,axis=0)
                # Reconstruct the prior scaling factor from today's adjusted close and yesterday's close.
                factor = (raw.adj_close/raw.Close)*scale
                prev = factor.ffill().shift()
                overlap = from_csv(arcs['overlap'],'overlap/'+market+'_'+t+'.csv').loc[:'2026-07-01']
                initial = (past.close / overlap.Close).dropna()
                f['open'] = raw.Open*prev.fillna(initial.iloc[-1] if len(initial) else np.nan)
                f.loc[raw.raw_high_invalid.eq(1),'high'] = np.nan
                f.loc[raw.raw_low_invalid.eq(1),'low'] = np.nan
                f = pd.concat([past,f])
                f.loc[~f.volume.gt(0),['close','high','low','volume']] = np.nan
            assert f.index.is_unique, t
            series[t] = f[FIELDS].where(f[FIELDS].gt(0))
        benchmark = {'USA':'SPY','EU':'EXSA.DE','TR':'IE00B5BMR087'}[market]
        # Include every published rotation, local exchange dates from the benchmark.
        dates = series[benchmark].index.union(pd.DatetimeIndex(rotations.query('market == @market').date))
        dates = dates[(dates >= '2004-01-01') & (dates <= '2026-11-12')].sort_values()
        names = list(catalog.index)
        values = {k: pd.DataFrame({t:f[k] for t,f in series.items()}).reindex(index=dates,columns=names).to_numpy() for k in FIELDS}
        np.savez_compressed(cache/(market+'.npz'), dates=dates.to_numpy(),names=np.array(names),**values)
        print(market,len(dates),len(series),flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('inputs',type=Path)
    parser.add_argument('cache',type=Path)
    args = parser.parse_args()
    build(args.inputs,args.cache)
