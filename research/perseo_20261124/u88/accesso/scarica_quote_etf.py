"""Scarica gli archivi pubblici di ETF_ARCHIVI.csv. Richiede pandas e openpyxl."""
import csv
from io import BytesIO
from pathlib import Path
from urllib.request import Request, urlopen

import pandas as pd


def leggi_storico(fonte):
    richiesta = Request(fonte["url"], headers={"User-Agent": "Mozilla/5.0 (Perseo research)"})
    with urlopen(richiesta, timeout=30) as risposta:
        righe = pd.read_excel(BytesIO(risposta.read()), header=None)
    intestazione = righe.index[righe.iloc[:, 0] == "Date"].item()
    dati = righe.iloc[intestazione + 1:].copy()
    dati.columns = righe.iloc[intestazione]
    dati = dati[["Date", "NAV", "Shares Outstanding", "Total Net Assets"]].copy()
    dati.columns = ["nav_date", "nav", "shares_outstanding", "total_net_assets"]
    dati["nav_date"] = pd.to_datetime(dati["nav_date"], format="%d-%b-%Y", errors="coerce")
    in_periodo = dati["nav_date"].between(fonte["first_nav_date_checked"], fonte["last_nav_date_checked"])
    dati = dati.loc[in_periodo].sort_values("nav_date")
    for campo in ["nav", "shares_outstanding", "total_net_assets"]:
        dati[campo] = pd.to_numeric(dati[campo], errors="raise")
    if dati.empty or dati.isna().any().any() or not dati["nav_date"].is_unique:
        raise ValueError(f"Archivio incompleto o date duplicate per {fonte['ticker_us_or_isin_ucits']}")
    return dati


if __name__ == "__main__":
    with Path(__file__).with_name("ETF_ARCHIVI.csv").open() as elenco:
        for fonte in csv.DictReader(elenco):
            dati = leggi_storico(fonte)
            destinazione = Path(f"quote_{fonte['ticker_us_or_isin_ucits']}.csv")
            dati.to_csv(destinazione, index=False, date_format="%Y-%m-%d")
            print(f"{destinazione}: {len(dati)} osservazioni")
