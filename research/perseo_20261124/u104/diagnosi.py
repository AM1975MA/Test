"""Decompose U103's changes versus U100, including risk known before the order."""
import argparse
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT/"u103"))
from riaddestra import END, History, local_data, winners

MARKETS = ["EU","USA","TR"]


def analyse(cache, out):
    out.mkdir(exist_ok=True, parents=True)
    records, positions, conditional = [], [], []
    for m in MARKETS:
        s = pd.concat([pd.read_csv(p,parse_dates=["origine","fine"]) for p in
                       sorted((PROJECT/"u103/risultati").glob(f"punteggi_{m}_*.csv.gz"))], ignore_index=True)
        hist = History(m,cache,END)
        for day,g in s[s.fine.notna()].groupby("origine"):
            ids = hist.tickers.get_indexer(g.ticker)
            assert ids.min() >= 0
            t = hist.dates.get_loc(day)-1
            assert hist.dates[t]<day
            # The dummy input affects the historical-return forecast column only, never the risk residual.
            x,mom,_ = local_data(hist,t,ids,np.zeros(len(ids)))
            residual = x["neutra"][:,-1]
            risk_pct = pd.Series(residual).rank(pct=True).to_numpy()
            vol = np.nanstd(np.diff(hist.log[t-63:t+1,ids],axis=0),axis=0)*np.sqrt(252)
            ret = g.esito.to_numpy()
            old = g.scelto_U100.eq(1).to_numpy()
            new = g.scelto_U103.eq(1).to_numpy()
            assert old.sum()==new.sum()
            top, bottom = winners(ret),winners(-ret)
            observed = np.isfinite(ret)
            for cohort,mask in [("U100",old),("U103",new),("entrati",new&~old),("usciti",old&~new),("comuni",new&old)]:
                ok = mask & observed
                vals = ret[ok]
                records.append(dict(mercato=m,origine=day,gruppo=cohort,n=int(mask.sum()),osservati=len(vals),
                                    vol63=np.nanmean(vol[mask]),percentile_rischio=np.mean(risk_pct[mask]),
                                    sopra_quintile_rischio=np.mean(risk_pct[mask]>.8),
                                    top=np.nansum(top[ok]),bottom=np.nansum(bottom[ok]),lordo=np.mean(vals),
                                    guadagni=np.mean(np.maximum(vals,0)),perdite=np.mean(np.minimum(vals,0))))
            # Both comparisons use the identical predecision risk quintile and month.
            for bucket in range(5):
                in_bin=(risk_pct>bucket/5)&(risk_pct<=(bucket+1)/5)
                a=observed&new&~old&in_bin
                b=observed&old&~new&in_bin
                if a.any() and b.any():
                    conditional.append(dict(mercato=m,origine=day,quintile=bucket+1,entrati=a.sum(),usciti=b.sum(),
                        extra_top=top[a].mean()-top[b].mean(),extra_bottom=bottom[a].mean()-bottom[b].mean(),
                        extra_rendimento=ret[a].mean()-ret[b].mean()))
            # Nominal realised contribution of switches. US has complete execution and labels.
            if m=="USA":
                assert observed.all()
                for j in np.flatnonzero(old^new):
                    additional = 1 if new[j] else -1
                    positions.append(dict(origine=day,ticker=g.ticker.iloc[j],direzione=additional,
                        contributo_lordo=additional*ret[j]/old.sum(),top=top[j],bottom=bottom[j]))
    pd.DataFrame(records).to_csv(out/"diagnosi_mesi.csv",index=False,float_format="%.10g")
    cond = pd.DataFrame(conditional)
    cond.to_csv(out/"confronto_quintili.csv",index=False,float_format="%.10g")
    pos = pd.DataFrame(positions)
    pos.to_csv(out/"sostituzioni_USA.csv",index=False,float_format="%.12g")
    pos.groupby("ticker").agg(episodi=("origine","size"),contributo_lordo=("contributo_lordo","sum")).sort_values(
        "contributo_lordo").to_csv(out/"attribuzione_USA.csv",float_format="%.12g")
    summary=[]
    for (m,c),g in pd.DataFrame(records).groupby(["mercato","gruppo"]):
        summary.append(dict(mercato=m,gruppo=c,osservati=g.osservati.sum(),top=g.top.sum(),bottom=g.bottom.sum(),
            P_estremo=(g.top.sum()+g.bottom.sum())/g.osservati.sum(),
            P_top_se_estremo=g.top.sum()/(g.top.sum()+g.bottom.sum()),
            percentile_rischio=g.percentile_rischio.mean(),sopra_quintile_rischio=g.sopra_quintile_rischio.mean(),
            vol63=g.vol63.mean(),lordo=g.lordo.mean(),guadagni=g.guadagni.mean(),perdite=g.perdite.mean()))
    pd.DataFrame(summary).to_csv(out/"diagnosi.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("cache",type=Path)
    p.add_argument("out",type=Path)
    args=p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        analyse(args.cache,args.out)
