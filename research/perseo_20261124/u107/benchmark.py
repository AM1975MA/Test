"""Price the existing market reference from the same opens and daily marks as the active accounts."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from crescita import History,END,simulate
from panel import BM,calendar
from sintesi import segment_nav,measure


def compare(cache,work,out):
    summaries,attribution=[],[]
    for m,ticker in BM.items():
        dest=work/m/"benchmark"
        dest.mkdir(exist_ok=True,parents=True)
        hist=History(m,cache,END)
        dates=calendar(m,hist.dates)
        dates=dates[dates.year>=2020]
        orders=pd.DataFrame(dict(origine=dates,ticker=ticker,modello="benchmark",scelta="passivo",peso=1.))
        orders.to_csv(dest/"scelte.csv.gz",index=False)
        with np.load(cache/(m+".npz")) as f:
            op=f["open"][:len(hist.dates)]
        simulate(hist,op,m,dest)
        account=pd.read_csv(dest/"aperture.csv.gz",parse_dates=["data"])
        daily=pd.read_csv(dest/"nav.csv.gz",parse_dates=["data"]).set_index("data")
        months=pd.DataFrame(dict(origine=dates[:-1],fine=dates[1:],netto=np.diff(account.apertura)/account.apertura.to_numpy()[:-1],quota=np.nan))
        blocks=segment_nav(daily,months)
        active=pd.read_csv(out/f"mesi_{m}.csv",parse_dates=["origine","fine"])
        joined=active.merge(months[["origine","fine","netto"]].rename(columns={"netto":"passivo"}),on=["origine","fine"],validate="many_to_one")
        for (model,up),g in joined.groupby(["modello",joined.passivo>=0]):
            excess=np.log1p(g.netto)-np.log1p(g.passivo)
            attribution.append(dict(mercato=m,ticker=ticker,modello=model,benchmark_nonnegativo=bool(up),
                                    mesi=len(g),attivo_medio=g.netto.mean(),passivo_medio=g.passivo.mean(),
                                    eccesso_log_sommato=excess.sum()))
        for period,g in [("intero",months),*months.groupby(months.origine.dt.year)]:
            row=measure(g,blocks)
            row.pop("vincitori")
            summaries.append(dict(mercato=m,ticker=ticker,periodo=period,**row))
    pd.DataFrame(attribution).to_csv(out/"mesi_rialzo_ribasso.csv",index=False,float_format="%.12g")
    pd.DataFrame(summaries).to_csv(out/"benchmark.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for f in ["cache","work","out"]:
        p.add_argument(f,type=Path)
    a=p.parse_args()
    compare(a.cache,a.work,a.out)
