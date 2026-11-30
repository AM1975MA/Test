"""Verifica della forma del punteggio e finestra separata di novembre."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import rankdata

from selezione import FEATURES, JULY, REFERENCE, RESULTS, monthly_moments, summary
from ranking_tr import signals


def transform(x,model):
    if model=="BASE":
        return x
    return np.concatenate([x]+[2*np.maximum(x-k,0.) for k in (-.25,0.,.25)],axis=-1)


def partial(prices_file,p):
    with np.load(prices_file) as src:
        d=pd.DatetimeIndex(src["dates"])
        prices=src["close"]
        names=src["names"]
    np.testing.assert_array_equal(names,p["isin"])
    entry,end=d.get_loc("2026-11-02"),d.get_loc("2026-11-13")
    cat=pd.read_csv(REFERENCE/"CATALOGO_TR.csv").set_index("isin").loc[names].copy()
    cat["first"]=pd.to_datetime(cat.inception_date).fillna(pd.Timestamp.max)
    cat["id"]=names
    cat["col"]=np.arange(len(names))
    order=cat.sort_values(["xetra_vetted","first","id"],ascending=[False,True,True]).col.to_numpy()
    codes=pd.Index(p["families"]).get_indexer(cat.family)
    feats,ok=signals(prices,entry-1)
    available=order[ok[order]]
    _,first=np.unique(codes[available],return_index=True)
    chosen=available[first]
    rep=np.full(len(p["families"]),-1,int)
    rep[codes[chosen]]=chosen
    x=np.full((len(rep),5),np.nan)
    x[codes[chosen]]=(rankdata(feats[chosen,:5],axis=0)-.5)/len(chosen)-.5
    y=np.full(len(rep),np.nan)
    y[codes[chosen]]=np.log(prices[end,chosen]/prices[entry,chosen])
    np.savez_compressed(RESULTS/"NOVEMBRE.npz",representative=rep,x=x,y=y,
                       entry=d[entry].to_datetime64(),known=d[entry-1].to_datetime64(),end=d[end].to_datetime64())


def run(prices_file=None):
    with np.load(REFERENCE/"PANNELLO_MENSILE.npz") as s:
        p=dict(s)
    if prices_file:
        partial(prices_file,p)
    with np.load(RESULTS/"NOVEMBRE.npz") as s:
        nov=dict(s)
    assert list(p["features"][:5])==FEATURES
    x=p["x"][:,:,:5].astype(float)
    names,ids=p["families"],p["isin"]
    dates,ends,known=[pd.DatetimeIndex(p[k]) for k in ("dates","end","known")]
    freeze=known[dates.get_loc(JULY)]
    rows,fit=[],[]
    for model in ("BASE","CURVA"):
        design=transform(x,model)
        gram,grad=monthly_moments(design,p["y"][:,:,0],(p["representative"]>=0).astype(int),"FAMIGLIE")
        for t in range(len(dates)+1):
            november=t==len(dates)
            if november:
                date=pd.Timestamp(nov["entry"].item(),unit="ns")
                cutoff=pd.Timestamp(nov["known"].item(),unit="ns")
                data,rep,r=nov["x"],nov["representative"],nov["y"][:,None]
                period="NOV_PARZIALE"
            else:
                date=dates[t]
                cutoff=min(known[t],freeze)
                data,rep,r=x[t],p["representative"][t],p["y"][t]
                period="STORIA" if date<JULY else "LUG_OTT"
            used=np.flatnonzero(ends<cutoff)
            if len(used)<24:
                continue
            assert ends[used[-1]]<cutoff<date
            coef=np.linalg.solve(gram[used].mean(axis=0)+.02*np.eye(gram.shape[-1]),grad[used].mean(axis=0))
            fit.append(dict(data=date,modello=model,cutoff=cutoff,ultimo_esito=ends[used[-1]],n_mesi=len(used),
                            **{f"w{i}":v for i,v in enumerate(coef)}))
            scores=transform(data,model)@coef
            valid=np.flatnonzero(np.isfinite(scores))
            np.testing.assert_array_equal(valid,np.flatnonzero(rep>=0))
            order=valid[np.lexsort((names[valid],-scores[valid]))]
            a,b=order[:2]
            assert a!=b and rep[a]!=rep[b]
            for lag,y in enumerate(r.T):
                obs=np.isfinite(y)&(rep>=0)
                pct=np.full(len(rep),np.nan)
                pct[obs]=(rankdata(y[obs])-.5)/obs.sum()
                selected=pct[[a,b]]
                full=np.isfinite(selected).all()
                wins=int(sum(selected>=.75)) if full else np.nan
                losers=int(sum(selected<.25)) if full else np.nan
                rows.append(dict(data=str(date.date()),periodo=period,ritardo=lag,modello=model,
                                 A=ids[rep[a]],B=ids[rep[b]],famiglia_A=names[a],famiglia_B=names[b],
                                 percentile_A=pct[a],percentile_B=pct[b],vincenti=wins,peggiori=losers,saldo=wins-losers,
                                 percentile=selected.mean(),rendimento=np.expm1(y[[a,b]]).mean(),
                                 completo=full,percentile_vol=data[[a,b],3].mean()+.5,candidati=len(valid),misurati=obs.sum()))
    df=pd.DataFrame(rows)
    df.to_csv(RESULTS/"SCELTE_CURVA.csv",index=False,float_format="%.12g")
    pd.DataFrame(fit).to_csv(RESULTS/"FIT_CURVA.csv",index=False,float_format="%.17g")
    out=summary(df,models=("BASE","CURVA"))
    out.to_csv(RESULTS/"CONFRONTI_CURVA.csv",index=False,float_format="%.12g")
    g=df[(df.ritardo==0)&df.periodo.ne("NOV_PARZIALE")].pivot(index=["data","periodo"],columns="modello",values="saldo").dropna()
    g["differenza"]=g.CURVA-g.BASE
    g=g.reset_index()
    g["blocco"]=np.where(g.periodo=="STORIA",g.data.str[:4],g.periodo)
    years=g.groupby("blocco").differenza.agg(["count","sum","mean"]).reset_index()
    h=g.loc[g.periodo=="STORIA","differenza"].sort_values().iloc[:-3]
    years.loc[len(years)]=["STORIA_SENZA_3",len(h),h.sum(),h.mean()]
    years.to_csv(RESULTS/"PER_ANNO.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--prezzi",type=Path)
    run(cli.parse_args().prezzi)
