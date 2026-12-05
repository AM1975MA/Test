"""Reconstruct the size and coverage of the original U105 adjustment around the cut."""
import argparse
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT/'u105'))
from ranking import forecast, END, selected


def audit(m, cache, work, out):
    hist, scores = forecast(m,cache,work/m/"audit",END)
    scores.to_pickle(work/m/"u105.pkl")
    rows = []
    for day, group in scores[scores.fine.notna()].groupby("origine"):
        g = group.sort_values(["U103","ticker"],ascending=[False,True]).reset_index(drop=True)
        k = (len(g)+9)//10
        assert k>1 and 2*k<=len(g)
        base = g.U103.to_numpy()
        delta = (g.U105-g.U103).to_numpy()
        score = g.U105.to_numpy()
        ref = set(range(k))
        chosen = set(selected(g,"U105").index)
        cutoff = (base[k-1]+base[k])/2
        # A hard sufficient condition for no swap, even for the most favourable signs.
        cap = delta[k:].max()-delta[:k].min()
        gap = base[k-1]-base[k]
        swaps = len(chosen-ref)
        assert swaps == len(ref-chosen) and (swaps==0 or cap >= gap-1e-14)
        # Exact extremal challenger vs weakest preselected after the correction.
        edge = score[k:].max()-score[:k].min()
        if abs(edge)>1e-14:
            assert (edge>0) == (swaps>0)
        rows.append(dict(origine=day,k=k,candidati=len(g),swaps=swaps,
                         raw_obs=g.tenuta.notna().sum(),attivi=np.count_nonzero(delta),
                         raw_top=g.tenuta.iloc[:k].notna().sum(),attivi_top=np.count_nonzero(delta[:k]),
                         raw_vicini=g.tenuta.iloc[k-1:k+1].notna().sum(),
                         attivi_vicini=np.count_nonzero(delta[k-1:k+1]),
                         beta=g.coefficiente.iloc[0],gap=gap,limite=cap,mesi_impossibili=int(gap>cap),
                         inversione_massima=edge,spostamento_soglia=delta[k]-delta[k-1],
                         cap_out=max(delta[k:]),ampiezza_in=max(-delta[:k]),
                         distanza_uscente=base[k//2]-cutoff,delta_abs_medio_top=np.abs(delta[:k]).mean(),
                         delta_abs_medio_top2k=np.abs(delta[:2*k]).mean(),
                         q25_base=g.U103.quantile(.25),q75_base=g.U103.quantile(.75)))
    result = pd.DataFrame(rows)
    old = pd.read_csv(PROJECT/f"u105/risultati/mesi_{m}.csv",parse_dates=["origine"]).query('modello=="U105"').sort_values("origine")
    np.testing.assert_array_equal(result.swaps,old.sostituzioni)
    np.testing.assert_allclose(result.beta,old.beta,rtol=1e-12,atol=1e-15)
    result.to_csv(out/f"diagnosi_{m}.csv",index=False,float_format="%.12g")
    shifts = (scores.U105-scores.U103).abs()
    stats = []
    for day,g in scores[scores.fine.notna()].groupby("origine"):
        k=(len(g)+9)//10
        top=selected(g,"U103")
        band=g.sort_values(["U103","ticker"],ascending=[False,True]).head(2*k)
        for group,ids in [("paniere",g.index),("primi_2k",band.index),("top",top.index)]:
            use=shifts.loc[ids]
            stats.append(dict(origine=day, gruppo=group,n=len(ids),osservabili=g.loc[ids,"tenuta"].notna().sum(),
                              spostati=(use>0).sum(),assoluto_totale=use.sum()))
    pd.DataFrame(stats).to_csv(out/f"copertura_{m}.csv",index=False,float_format="%.12g")
    print(m,"diagnosi verificata",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market")
    for f in ["cache","work","out"]:
        p.add_argument(f,type=Path)
    a=p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        audit(a.market,a.cache,a.work,a.out)
