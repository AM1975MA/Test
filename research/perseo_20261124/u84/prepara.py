"""Rebuild original local-market bars and extract only the needed verified U83 ledgers."""
import csv
import gzip
import hashlib
from io import BytesIO
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd
import zstandard as zstd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0, str(PROJECT / "u83"))
sys.path.insert(0, str(PROJECT / "u76"))
from archivio import archive_reader
from quotes import build_bars

MARKETS = {"USA": "SPY", "EU": "SXR8.DE", "TR": "IE00B5BMR087"}
CACHE = Path("work84")

def ledgers():
    src = PROJECT / "u83/results"
    rows = list(csv.DictReader((src / "INVENTARIO.csv").open()))
    records = {r["sha256_csv"]: r for r in rows}
    needed = [r for r in rows if "/U76/TOTALE/" in r["path"]
              and Path(r["path"]).name in ("ORDINI.csv.gz", "NAV.csv.gz","SEGNALI.csv")]
    with archive_reader(src) as z:
        memo = {}
        def get(sha):
            if sha not in memo:
                base = records[sha]["dictionary"]
                dictionary = zstd.ZstdCompressionDict(get(base), dict_type=zstd.DICT_TYPE_RAWCONTENT) if base else None
                data = zstd.ZstdDecompressor(dict_data=dictionary).decompress(z.read(sha))
                assert hashlib.sha256(data).hexdigest() == sha
                memo[sha] = data
            return memo[sha]
        for r in needed:
            period, _, _, market, name = r["path"].split("/")
            target = CACHE / period / market / name
            target.parent.mkdir(parents=True, exist_ok=True)
            data = get(r["sha256_csv"])
            target.write_bytes(gzip.compress(data, mtime=0) if name.endswith(".gz") else data)

def prepare():
    ledgers()
    required = ("PERSEO_U19_CODICE_RISULTATI.zip", "PERSEO_U19_DATI_COMPLETI.zip",
                "OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip", "OLC100_20261112_SOURCE_FINAL.zip",
                "OLC100_CAPTURE_RECHECK_20261112.zip", "PERSEO_U56_OHLC_20261102_20261126.csv",
                "PERSEO_U35_VALORE_DECISIONI_20261126.zip")
    digests = pd.read_csv(PROJECT / "u76/INPUT_SHA256.csv").set_index("name").sha256
    for name in required:
        path, = Path("inputs").rglob(name)
        with path.open("rb") as f:
            assert hashlib.file_digest(f, "sha256").hexdigest() == digests[name], name
    with ZipFile(next(Path("inputs").rglob(required[-1]))) as z:
        member, = [n for n in z.namelist() if n.endswith("/new_quotes/MASSIVE_OHLC_USA.csv")]
        z.extract(member, "review_src")
    for market, index in MARKETS.items():
        root = CACHE / "full" / market
        nav = pd.read_csv(root / "NAV.csv.gz", parse_dates=["date"])
        dates = pd.DatetimeIndex(nav.date.unique()).sort_values()
        pairs = pd.read_csv(root / "SEGNALI.csv")[["a","b"]].stack()
        traded = sorted(set(pd.read_csv(root / "ORDINI.csv.gz").ticker) | set(pairs) | {index})
        names = traded
        if market != "TR":
            with ZipFile(next(Path("inputs").rglob(required[0]))) as z:
                pattern = ("USA149" if market == "USA" else "EU165") + "_ORIGINAL_STATE.npz"
                p, = [n for n in z.namelist() if n.endswith(pattern)]
                with np.load(BytesIO(z.read(p))) as original:
                    names = [str(n) for n in original["tickers"] if "_CASH_" not in n]
        bars = build_bars(market, dates, names)
        for k in ("O", "C"):
            bars[k][traded].to_pickle(CACHE / f"{market}_{k}.pkl")
        print(market, len(dates), len(traded), flush=True)

if __name__ == "__main__":
    prepare()
