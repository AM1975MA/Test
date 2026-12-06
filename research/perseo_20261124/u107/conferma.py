"""Use U107 solely on replacements proposed by three pre-existing rankings."""
import argparse
from pathlib import Path
import warnings
import numpy as np
import pandas as pd
from crescita import END,PREFIX,REFERENCE,PROJECT,forecast,simulate,winners
from riaddestra import frame

BASES=("U100","U104",REFERENCE)


def choose(m,cache,dest,cut):
    hist,opening,orders,_,scores=forecast(m,cache,dest,cut)
    raw=frame(m,cache,cut)[["date","ticker","ret","end"]].rename(columns={"date":"origine"})
    scores=scores.merge(raw,on=["origine","ticker"],validate="one_to_one")
    proposed={(mod,day):set(g.ticker) for (mod,day),g in orders[orders.modello.isin(BASES)].groupby(["modello","origine"])}
    previous={mod:set() for mod in BASES}
    prior_t=None
    selections,months=[],[]
    for day,g in scores.groupby("origine"):
        t=hist.dates.get_loc(day)
        g=g.set_index("ticker")
        hi,lo = (pd.Series(winners(x),index=g.index) for x in (g.ret.to_numpy(),-g.ret.to_numpy()))
        for base in BASES:
            target=proposed[base,day]
            keep=set()
            if prior_t is not None and g.mesi_fit.iloc[0]>=12:
                names=sorted(previous[base].intersection(g.index))
                op=opening[prior_t,hist.tickers.get_indexer(names)]
                keep={name for name,price in zip(names,op) if np.isfinite(price) and price>0}
            common=target & keep
            candidates=sorted((target | keep)-common)
            value=g.loc[candidates,"U107"] + .003*np.array([name in keep for name in candidates])
            ranked=value.sort_values(ascending=False,kind="stable")
            picks=common.union(ranked.index[:len(target)-len(common)])
            assert len(picks)==len(target) and common<=picks
            model=base+"_conferma"
            selections.append(pd.DataFrame(dict(origine=day,ticker=sorted(picks),modello=model,scelta="decile",peso=1/len(picks))))
            if pd.notna(g.end.iloc[0]):
                months.append(dict(origine=day,fine=g.end.iloc[0],modello=model,k=len(picks),mesi_fit=g.mesi_fit.iloc[0],
                                   quota=hi.loc[sorted(picks)].sum()/hi.sum(),bottom=lo.loc[sorted(picks)].sum()/lo.sum(),
                                   diversi_da_base=len(picks-target)))
            previous[base]=picks
        prior_t=t
    return hist,opening,pd.concat(selections,ignore_index=True),pd.DataFrame(months)


def run(m,cache,work,out):
    dest=work/m/"conferma"
    h,opening,orders,months=choose(m,cache,dest,END)
    orders.to_csv(dest/"scelte.csv.gz",index=False,float_format="%.15g")
    simulate(h,opening,m,dest)
    op=pd.read_csv(dest/"aperture.csv.gz",parse_dates=["data"]).rename(columns={"data":"origine"})
    op["netto"]=op.groupby("modello").apertura.shift(-1)/op.apertura-1
    months=months.merge(op[["origine","modello","netto"]],on=["origine","modello"],validate="one_to_one")
    assert len(months)==82*3 and months.netto.notna().all()
    _,_,short,_=choose(m,work/m/"taglio",dest/"prefisso",PREFIX)
    pd.testing.assert_frame_equal(orders[orders.origine<=PREFIX].reset_index(drop=True),short,check_exact=True)
    months.to_csv(out/f"mesi_conferma_{m}.csv",index=False,float_format="%.15g")
    orders.to_csv(out/f"scelte_conferma_{m}.csv.gz",index=False,float_format="%.15g",compression={"method":"gzip","mtime":0})
    print(m,len(months),"portafogli mensili verificati",flush=True)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market",choices=["EU","USA","TR"])
    for f in ["cache","work","out"]:
        p.add_argument(f,type=Path)
    a=p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        run(a.market,a.cache,a.work,a.out)
