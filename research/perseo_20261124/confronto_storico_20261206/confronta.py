"""Rebase archived NAVs/returns to the same dates; keep each account's original execution."""
import argparse
import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
START = pd.Timestamp("2020-01-02")
JULY = pd.Timestamp("2026-07-01")
NOVEMBER = pd.Timestamp("2026-11-02")
MARKETS = ("USA","EU","TR")


def monthly_wealth(df, column):
    d = df.sort_values("date")
    assert d.date.is_unique and d.end.is_unique and d[column].notna().all()
    np.testing.assert_array_equal(d.end.iloc[:-1].values, d.date.iloc[1:].values)
    dates = pd.DatetimeIndex([d.date.iloc[0], *d.end])
    return pd.Series(np.r_[1., np.cumprod(1+d[column].to_numpy())], index=dates)


def stats(nav, dates, label, market, method):
    v = nav.reindex(dates)
    assert v.notna().all() and (v>0).all() and v.index.is_unique
    ratio = v.iloc[-1]/v.iloc[0]
    days = (dates[-1]-dates[0]).days
    return dict(periodo=label, mercato=market, versione=method,
                inizio=dates[0].date(), fine=dates[-1].date(), mesi=len(dates)-1,
                cagr=np.expm1(np.log(ratio)*365.2425/days), rendimento_cumulato=ratio-1)


def run(v2_file, out):
    digest = hashlib.sha256(v2_file.read_bytes()).hexdigest()
    if digest != "f0ae89302c6b775df379fd11bb3902a6cad352a0c67a2427326e8baa8362564e":
        raise ValueError("Il file NAV non corrisponde alla curva V2 archiviata.")
    ref = pd.read_csv(PROJECT/"u93/results/rendimenti_mensili.csv.gz",parse_dates=["date","end"])
    ref = ref.query("bps==15 and lag==0 and slip==0")
    eu = pd.read_csv(PROJECT/"u94/results/mensili.csv.gz",parse_dates=["date","end"]).query(
        'market=="EU" and bps==15 and lag==0 and slip==0')
    v2 = pd.read_csv(v2_file,parse_dates=["date"]).set_index("date").V2_indice_base100
    assert v2.index.is_unique and v2.index.max()==JULY
    rows, annual = [], []
    for m in MARKETS:
        g = ref[ref.market.eq(m)]
        control = monthly_wealth(g,"CONTROLLO")
        dates = control.index
        assert dates.min()==START and dates.max()==NOVEMBER and len(dates)==83
        historic = pd.read_csv(PROJECT/f"u90/risultati/NAV_{m}.csv.gz",parse_dates=["date"]).query(
            'method=="MOMENTUM_2020" and bps==15 and lag==0').set_index("date").nav
        assert historic.index.is_unique
        last = pd.read_csv(PROJECT/f"u107/risultati/mesi_{m}.csv",parse_dates=["origine","fine"]).rename(
            columns={"origine":"date","fine":"end"})
        models = {"U90_storico":historic,"U93_controllo_geografico":control}
        if m=="EU":
            models["U94_candidata_europea"]=monthly_wealth(eu,"NATIVO_ROSA_SECONDA")
        for model in ["U107","U107_costi",{"USA":"U100","EU":"U106_60m","TR":"U104"}[m]]:
            models[model]=monthly_wealth(last[last.modello.eq(model)],"netto")
        if m=="USA":
            models["ETF_Trader_V2_149"]=v2
        for model,nav in models.items():
            for end in [JULY,NOVEMBER]:
                if end<=nav.index.max():
                    rows.append(stats(nav, dates[dates<=end], "comune_luglio" if end==JULY else "perseo_novembre", m, model))
            dates_available=dates[dates<=min(nav.index.max(),NOVEMBER)]
            intervals=pd.DataFrame({"start":dates_available[:-1],"stop":dates_available[1:]})
            for year,part in intervals.groupby(intervals.start.dt.year):
                annual.append(stats(nav,pd.DatetimeIndex([part.start.iloc[0],*part.stop]),str(year),m,model))
    out.mkdir(exist_ok=True,parents=True)
    pd.DataFrame(rows).to_csv(out/"confronto.csv",index=False,float_format="%.12g")
    pd.DataFrame(annual).to_csv(out/"annuali.csv",index=False,float_format="%.12g")
    print("SHA256 NAV V2",digest)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("v2_file",type=Path)
    p.add_argument("out",type=Path)
    a=p.parse_args()
    run(a.v2_file,a.out)
