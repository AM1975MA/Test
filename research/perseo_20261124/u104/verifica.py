"""One ablation: +1 for top decile, -1 for bottom decile, 0 otherwise."""
import argparse
from collections import deque
from pathlib import Path
import sys
import warnings

import numpy as np
import pandas as pd

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/"u103"))
from riaddestra import END, PREFIX, History, Ridge, frame, local_data, rank, selected, simulate, weekly, winners
from confronta import metrics, paired_interval

MODELS = ("U100","U103","U104")


def forecast(m,cache,dest,end):
    hist=History(m,cache,end)
    dest.mkdir(exist_ok=True,parents=True)
    state=weekly(hist,m,dest)
    roster=frame(m,cache,end)
    engines={model:Ridge(5) for model in MODELS}
    pending=deque()
    snapshots=[]
    attribution=[]
    for day,g in roster.groupby("date",sort=True):
        while pending and pending[0][0]<day:
            _,x,r=pending.popleft()
            if np.isfinite(r).sum()<8:
                continue
            ranked=rank(r)
            ranked[~np.isfinite(r)]=np.nan
            top=winners(r)
            bottom=winners(-r)
            valid=np.isfinite(r)
            assert np.allclose(np.nansum(top-bottom),0) and np.array_equal(valid,np.isfinite(bottom))
            for model,target in zip(MODELS,(ranked,top,top-bottom)):
                engines[model].add(x,target,np.ones(len(r)))
        assert len({fit.n for fit in engines.values()})==1
        t=hist.dates.get_loc(day)-1
        ids=hist.tickers.get_indexer(g.ticker)
        assert ids.min()>=0 and g.family.is_unique and (g.known==hist.dates[t]).all() and hist.dates[t]<day
        features,mom,_=local_data(hist,t,ids,state[day][ids])
        x=features["neutra"]
        fallback=np.mean(np.column_stack([rank(v) for v in mom.T]),axis=1)
        if day.year>=2020:
            row=pd.DataFrame(dict(origine=day,fine=g.end,ticker=g.ticker,esito=g.ret,mesi_fit=engines["U104"].n))
            for model,fit in engines.items():
                row[model]=fit.predict(x,fallback)
                # Frozen-coefficient attribution, evaluated before the month return.
                if pd.notna(g.end.iloc[0]):
                    beta=fit.predict(np.eye(5),np.zeros(5))[-1]
                    counterfactual=row[model]-beta*x[:,-1]
                    scores=pd.DataFrame({"ticker":row.ticker, "full":row[model], "no_risk":counterfactual,
                                         "risk_pct":pd.Series(x[:,-1],index=row.index).rank(pct=True)})
                    observed=selected(scores,"full")
                    alternative=selected(scores,"no_risk")
                    attribution.append(dict(origine=day,modello=model,beta_rischio=beta,
                        selezioni=len(observed),sostituzioni=len(set(observed.ticker)-set(alternative.ticker)),
                        quota_quintile_rischio=(observed.risk_pct>.8).mean(),
                        quota_quintile_senza_termine=(alternative.risk_pct>.8).mean()))
            snapshots.append(row)
        if pd.notna(g.end.iloc[0]):
            pending.append((g.end.iloc[0],x,g.ret.to_numpy()))
    return hist,pd.concat(snapshots,ignore_index=True),pd.DataFrame(attribution)


def evaluate(scores):
    orders,results=[],[]
    for day,g in scores.groupby("origine"):
        r=g.esito.to_numpy()
        hi=pd.Series(winners(r),index=g.index)
        lo=pd.Series(winners(-r),index=g.index)
        for model in MODELS:
            pick=selected(g,model)
            orders.append(pick[["origine","ticker"]].assign(modello=model,scelta="decile",peso=1/len(pick)))
            if pd.isna(g.fine.iloc[0]):
                continue
            k=hi.sum()
            assert k>0 and np.isclose(k,lo.sum())
            results.append(dict(origine=day,fine=g.fine.iloc[0],modello=model,candidati=len(g),selezionati=len(pick),
                                osservati=pick.esito.count(),top=hi.loc[pick.index].sum(),bottom=lo.loc[pick.index].sum(),
                                quota=hi.loc[pick.index].sum()/k,quota_bottom=lo.loc[pick.index].sum()/k))
    return pd.concat(orders,ignore_index=True),pd.DataFrame(results)


def run(m,cache,work,out):
    dest=work/m
    hist,scores,attribution=forecast(m,cache,dest,END)
    archive=PROJECT/"u103/risultati"
    source=pd.concat([pd.read_csv(x,parse_dates=["origine","fine"]) for x in sorted(archive.glob(f"punteggi_{m}_*.csv.gz"))])
    keys=["origine","ticker"]
    a=scores.sort_values(keys).reset_index(drop=True)
    b=source.sort_values(keys).reset_index(drop=True)
    pd.testing.assert_frame_equal(a[keys+["fine","mesi_fit"]],b[keys+["fine","mesi_fit"]])
    for c in ["esito","U100","U103"]:
        np.testing.assert_allclose(a[c],b[c],rtol=2e-10,atol=1e-12,equal_nan=True)
    orders,monthly=evaluate(scores)
    for model in ("U100","U103"):
        picks=orders[orders.modello.eq(model)][keys].sort_values(keys)
        pd.testing.assert_frame_equal(picks.reset_index(drop=True),b[b["scelto_"+model].eq(1)][keys].reset_index(drop=True))
    orders.to_csv(dest/"scelte.csv.gz",index=False,float_format="%.15g")
    with np.load(cache/(m+".npz")) as f:
        opening=f["open"][:len(hist.dates)]
    simulate(hist,opening,m,dest)
    op=pd.read_csv(dest/"aperture.csv.gz",parse_dates=["data"]).rename(columns={"data":"origine"})
    op["netto"]=op.groupby("modello").apertura.shift(-1)/op.apertura-1
    monthly=monthly.merge(op[["origine","modello","netto"]],on=["origine","modello"],validate="one_to_one")
    assert len(monthly)==3*82 and monthly.netto.notna().all()
    past=pd.read_csv(archive/f"mesi_{m}.csv",parse_dates=["origine","fine"])
    cols=["origine","modello"]
    current=monthly[monthly.modello.ne("U104")].sort_values(cols)
    past=past.sort_values(cols)
    np.testing.assert_array_equal(current[cols].values,past[cols].values)
    for col in ["quota","netto"]:
        np.testing.assert_allclose(current[col].values,past[col].values,rtol=1e-10,atol=1e-12)
    subcache=dest/"taglio"
    subcache.mkdir(exist_ok=True)
    with np.load(cache/(m+".npz")) as f:
        take=pd.DatetimeIndex(f["dates"])<=PREFIX
        np.savez_compressed(subcache/(m+".npz"),**{k:f[k] if k=="names" else f[k][take] for k in f.files})
    _,short,_=forecast(m,subcache,dest/"prefisso",PREFIX)
    cols=keys+list(MODELS)+["mesi_fit"]
    pd.testing.assert_frame_equal(scores[scores.origine<=PREFIX][cols].reset_index(drop=True),short[cols],check_exact=True)
    out.mkdir(exist_ok=True,parents=True)
    attribution.to_csv(out/f"attribuzione_rischio_{m}.csv",index=False,float_format="%.12g")
    monthly.to_csv(out/f"mesi_{m}.csv",index=False,float_format="%.15g")
    flags=orders[orders.modello.eq("U104")][keys].assign(scelto=1)
    final=scores[keys+["U104"]].merge(flags,on=keys,how="left",validate="one_to_one")
    final.scelto=final.scelto.fillna(0).astype(int)
    for year,g in final.groupby(final.origine.dt.year):
        g.to_csv(out/f"punteggi_{m}_{year}.csv.gz",index=False,float_format="%.12g",compression={"method":"gzip","mtime":0})
    print(m,len(scores),"punteggi",len(short),"punteggi al taglio",flush=True)


def summary(out):
    sums,annual,omit=[],[],[]
    for m in ["EU","USA","TR"]:
        g=pd.read_csv(out/f"mesi_{m}.csv",parse_dates=["origine","fine"])
        w=g.pivot(index=["origine","fine"],columns="modello",values=["quota","quota_bottom","netto"]).sort_index()
        w.columns=["_".join(c) for c in w.columns]
        w=w.reset_index()
        w["giorni"]=(w.fine-w.origine).dt.days
        w["anno"]=w.origine.dt.year
        variants=["U100","U103","U104"]
        # Apply U103's exact paired metrics and circular block-bootstrap to each comparison.
        def getstats(part,ci=False):
            d=dict(mesi=len(part),giorni=int(part.giorni.sum()))
            for ref in ["U100","U103"]:
                cols={name+"_"+model:name+"_"+key for name in ["quota","netto"] for model,key in [(ref,"U100"),("U104","U103")]}
                paired=part[list(cols)+["giorni"]].rename(columns=cols)
                stats=metrics(paired)
                for key,model in [("U100",ref),("U103","U104")]:
                    for name in ["quota","totale_netto","cagr"]:
                        d[name+"_"+model]=stats[name+"_"+key]
                if ci:
                    for key,v in paired_interval(paired).items():
                        d[key+"_vs_"+ref]=v
            for mod in variants:
                d["quota_bottom_"+mod]=part["quota_bottom_"+mod].mean()
            return d
        yearly=pd.DataFrame([dict(anno=y,**getstats(part)) for y,part in w.groupby("anno")]).set_index("anno")
        annual.append(yearly.reset_index().assign(mercato=m))
        for name,part in [("intero",w),("verifica_2024_2026",w[w.anno>=2024])]:
            sums.append(dict(mercato=m,prova=name,escluso="",**getstats(part,True)))
        for ref in ["U100","U103"]:
            relative=np.log1p(yearly.totale_netto_U104)-np.log1p(yearly["totale_netto_"+ref])
            y=int(relative.idxmax())
            sums.append(dict(mercato=m,prova="senza_massimo_vantaggio_vs_"+ref,escluso=y,**getstats(w[w.anno!=y])))
        y=int(yearly.totale_netto_U104.idxmax())
        sums.append(dict(mercato=m,prova="senza_miglior_anno_U104",escluso=y,**getstats(w[w.anno!=y])))
        for y in yearly.index:
            omit.append(dict(mercato=m,escluso=y,**getstats(w[w.anno!=y])))
    pd.DataFrame(sums).to_csv(out/"sintesi.csv",index=False,float_format="%.12g")
    pd.concat(annual).to_csv(out/"annuali.csv",index=False,float_format="%.12g")
    pd.DataFrame(omit).to_csv(out/"esclusioni.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market",choices=["EU","USA","TR","sintesi"])
    for field in ["cache","work","out"]:
        p.add_argument(field,type=Path)
    a=p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        if a.market=="sintesi":
            summary(a.out)
        else:
            run(a.market,a.cache,a.work,a.out)
