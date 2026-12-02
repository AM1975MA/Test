"""Ricostruisce le barre TR del 2026 con il raccordo U59 già verificato."""
from pathlib import Path
import sys
import warnings
from zipfile import ZipFile
import numpy as np
import pandas as pd
PROJECT=Path(__file__).resolve().parents[2]

def prepare(inputs,out):
    out.mkdir(exist_ok=True,parents=True)
    with ZipFile(PROJECT/'u48/PERSEO_U48_RANKING_TICKER_20261128.zip') as arc:
        for name in arc.namelist():
            if name.startswith('u48_ranking/') and name.endswith('.py'):
                arc.extract(name,out)
    if not (out/'TAIL_TR.npz').exists():
        sys.path.insert(0,str(PROJECT/'u59'))
        from rank59 import bridge
        with ZipFile(inputs/'PERSEO_U19_DATI_COMPLETI.zip') as archive, ZipFile(inputs/'OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip') as source:
            names=pd.read_csv(archive.open('data/TR1846_CLASSIFICATION.csv'))
            with np.load(archive.open('data/TR1846_OHLCV.npz'),allow_pickle=False) as raw:
                older={k:raw[k] for k in ('dates','names','C','O','observed','open_observed')}
            with warnings.catch_warnings():
                warnings.simplefilter('ignore');bridge(names,older,archive,source,out)
    sources=out/'u19'/'sources';sources.mkdir(parents=True,exist_ok=True)
    with ZipFile(inputs/'PERSEO_U19_CODICE_RISULTATI.zip') as arc:
        item,=[p for p in arc.namelist() if p.endswith('/V6_PORT_SOURCE.py')]
        (sources/'V6_PORT_SOURCE.py').write_bytes(arc.read(item))
if __name__=='__main__':prepare(Path(sys.argv[1]),Path(sys.argv[2]))
