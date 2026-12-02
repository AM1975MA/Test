"""Dati con hash verificati. La cache ricostruibile resta esterna alla ricerca."""
from hashlib import file_digest
from io import BytesIO
from pathlib import Path
import gzip
import os
import subprocess
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
REPO = PROJECT.parents[1]
PREFIX = PROJECT.relative_to(REPO).as_posix()
PARENT = 'fe891dc2c549a5d0abaced2235c8ca34364a439f'
MARKETS = {'USA':'SPY','EU':'SXR8.DE','TR':'IE00B5BMR087'}
EXTERNAL = ('PERSEO_U19_CODICE_RISULTATI.zip','PERSEO_U19_DATI_COMPLETI.zip',
            'OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip','OLC100_20261112_SOURCE_FINAL.zip',
            'OLC100_CAPTURE_RECHECK_20261112.zip','PERSEO_U56_OHLC_20261102_20261126.csv',
            'PERSEO_U35_VALORE_DECISIONI_20261126.zip')


def blob(path):
    return subprocess.check_output(['git','-C',str(REPO),'show',f'{PARENT}:{PREFIX}/{path}'])


def csv(path, **kwargs):
    data = blob(path)
    if path.endswith('.gz'):
        data = gzip.decompress(data)
    return pd.read_csv(BytesIO(data), **kwargs)


def preparation(inputs, cache):
    sys.path.insert(0,str(PROJECT/'u76'))
    import quotes
    cache.mkdir(parents=True,exist_ok=True)
    inputs = inputs.resolve()
    hashes = csv('u76/INPUT_SHA256.csv').set_index('name').sha256
    paths = {name:next(inputs.rglob(name)) for name in EXTERNAL}
    for name,p in paths.items():
        with p.open('rb') as stream:
            if file_digest(stream,'sha256').hexdigest() != hashes[name]:
                raise ValueError(f'Impronta inattesa: {name}')
    quotes.INPUTS = inputs
    cwd = Path.cwd()
    os.chdir(cache)
    try:
        with ZipFile(paths[EXTERNAL[-1]]) as arc:
            member, = [s for s in arc.namelist() if s.endswith('/new_quotes/MASSIVE_OHLC_USA.csv')]
            arc.extract(member,'review_src')
        for market in MARKETS:
            dest=cache/f'{market}.npz'
            if dest.exists():
                continue
            nav=csv(f'u75/NAV_{market}.csv.gz',usecols=['date']).date
            dates=pd.DatetimeIndex(nav.unique()).sort_values()
            if market == 'TR':
                names=csv('u59/results/RACCORDO_ISIN.csv.gz')['isin'].to_numpy()
            else:
                stem=('USA149' if market=='USA' else 'EU165')+'_ORIGINAL_STATE.npz'
                with ZipFile(paths[EXTERNAL[0]]) as arc:
                    name,=[n for n in arc.namelist() if n.endswith('/'+stem)]
                    with np.load(BytesIO(arc.read(name))) as src:
                        names=[str(n) for n in src['tickers'] if '_CASH_' not in n]
            bars=quotes.build_bars(market, dates, names)
            np.savez_compressed(dest, dates=bars['O'].index.to_numpy(),names=np.array(names,dtype=str),
                                op=bars['O'].to_numpy(),cl=bars['C'].to_numpy())
            print('Quotazioni',market,len(dates),len(names),flush=True)
    finally:
        os.chdir(cwd)
    return hashes.loc[list(EXTERNAL)]


def categories(m):
    if m == 'TR':
        names=csv('u64/results/CATALOGO_TR.csv',usecols=['isin','family']).rename(columns={'isin':'ticker'})
        return names.set_index('ticker').family.fillna(names.set_index('ticker').index.to_series()).to_dict()
    names=csv('u69/FAMIGLIE.csv').query('market==@m').copy()
    prior=names.dropna(subset=['isin','family']).set_index('isin').family.to_dict()
    names['key']=names.family.fillna(names['isin'].map(prior)).fillna(names['isin']).fillna(names.ticker)
    return names.set_index('ticker').key.to_dict()


def decision_data(m):
    records=[]
    for y in range(2020,2027):
        records.append(csv(f'u76/results/{m}/CANDIDATI_{y}.csv.gz',usecols=['date','known','score_date','ticker','eligible','rank','score'],parse_dates=['date','known','score_date']))
    ranks=pd.concat(records)
    assert (ranks[['known','score_date']].max(axis=1)<ranks.date).all()
    plans=csv('u75/SEGNALI.csv',parse_dates=['date','known']).query('market==@m')
    protections=csv('u75/PIANI.csv',parse_dates=['date']).query('market==@m and method=="CONFERMA"')
    return ranks,plans,protections


def u46(cache):
    archive,=(PROJECT/'archivi').glob('*U46*.zip')
    with ZipFile(archive) as arc:
        module=arc.read('u46_causale/universe.py')
    path=cache/'u46_universe.py'
    path.write_bytes(module)
    sys.path.insert(0,str(cache))
    from u46_universe import cluster_sample
    return cluster_sample
