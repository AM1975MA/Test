"""Replay dei punteggi TR archiviati con cluster U46 ricalcolati sul paniere deduplicato."""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd
from scipy.stats import rankdata

from veto import scegli_coppia

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent
OUT = HERE/"results"
U66 = PARENT/"u66"/"results"
sys.path.insert(0,str(PARENT/"u46"))
sys.path.insert(0,str(PARENT/"u66"))
from universe import cluster_sample
from curva import transform
from selezione import REFERENCE, summary


def panels():
    with np.load(REFERENCE/"PANNELLO_MENSILE.npz") as s:
        rows={pd.Timestamp(date).strftime("%Y-%m-%d"):(pd.Timestamp(known),rep,x[:,:5].astype(float),y)
              for date,known,rep,x,y in zip(s["dates"],s["known"],s["representative"],s["x"],s["y"],strict=True)}
        ids,families=s["isin"],s["families"]
    with np.load(U66/"NOVEMBRE.npz") as s:
        date=np.datetime_as_string(s["entry"],unit="D")
        rows[date]=(pd.Timestamp(s["known"].item(),unit="ns"),s["representative"],s["x"],s["y"][:,None])
    return rows,ids,families


def build_clusters(rows, ids, families, active_dates, price_path):
    with np.load(price_path) as z:
        daily=pd.DatetimeIndex(z["dates"])
        close=z["close"]
        np.testing.assert_array_equal(ids,z["names"])
    labels=[]
    for date in active_dates:
        known,rep,_,_=rows[date]
        j=daily.get_loc(known)
        assert j>=126 and known<pd.Timestamp(date) and daily[j+1]==pd.Timestamp(date)
        eligible=np.flatnonzero(rep>=0)
        prices=close[j-126:j+1,rep[eligible]]
        returns=np.diff(np.log(prices),axis=0)
        fresh=np.isfinite(prices[-3:]).any(axis=0)
        cols,group,_=cluster_sample(returns,fresh)
        assignment=np.full(len(rep),-1,dtype=np.int32)
        if len(cols)>=8:
            assignment[eligible[cols]]=group
        labels.append(assignment)
    np.savez_compressed(OUT/"CLUSTER.npz",dates=np.array(active_dates,dtype=str),families=families,labels=np.stack(labels))


def run(price_path=None):
    rows,ids,families=panels()
    fits=pd.read_csv(U66/"FIT_CURVA.csv",float_precision="round_trip")
    orig=pd.read_csv(U66/"SCELTE_CURVA.csv").query("ritardo==0").set_index(["data","modello"])
    cat=pd.read_csv(REFERENCE/"CATALOGO_TR.csv").set_index("isin",verify_integrity=True)
    dates=sorted(fits.data.unique())
    if price_path:
        build_clusters(rows,ids,families,dates,price_path)
    with np.load(OUT/"CLUSTER.npz") as z:
        np.testing.assert_array_equal(z["dates"],dates)
        np.testing.assert_array_equal(z["families"],families)
        labels=dict(zip(dates,z["labels"],strict=True))
    events,changes,coverage=[],[],[]
    for date in dates:
        known,rep,x,ys=rows[date]
        cl=labels[date]
        eligible=np.flatnonzero(rep>=0)
        assert len(set(rep[eligible]))==len(eligible)
        assert not np.any((cl>=0)&(rep<0))
        coverage.append(dict(data=date,segnale=known,candidati=len(eligible),classificati=int((cl>=0).sum()),
                             cluster=len(np.unique(cl[cl>=0]))))
        for model in ("BASE","CURVA"):
            fit=fits.loc[(fits.data==date)&(fits.modello==model)].iloc[0]
            vals=transform(x,model)
            weights=fit[[f"w{i}" for i in range(vals.shape[1])]].to_numpy(dtype=float)
            score=vals@weights
            np.testing.assert_array_equal(eligible,np.flatnonzero(np.isfinite(score)))
            order=eligible[np.lexsort((families[eligible],-score[eligible]))]
            a0,b0=order[:2]
            before=orig.loc[(date,model)]
            assert (ids[rep[a0]],ids[rep[b0]])==(before.A,before.B)
            pair,reason=scegli_coppia(order,score,cl)
            ranked=order[cl[order]>=0]
            candidate=next((k for k in ranked[1:] if cl[k]!=cl[ranked[0]]),None) if len(ranked) else None
            unlimited=() if candidate is None else (ranked[0],candidate)
            initial_known=cl[a0]>=0 and cl[b0]>=0
            meta=dict(data=date,periodo=before.periodo,modello=model,segnale=str(known.date()),motivo=reason,
                      vecchio_A=before.A,vecchio_B=before.B,cluster_vecchio_A=int(cl[a0]),cluster_vecchio_B=int(cl[b0]),
                      vecchia_coppia_classificata=initial_known,violazione_precedente=bool(initial_known and cl[a0]==cl[b0]),
                      cambiata=tuple(pair)!=(a0,b0),diversa_da_ricerca_illimitata=pair!=unlimited)
            for slot,f in zip(("A","B"),pair,strict=bool(pair)):
                isin=ids[rep[f]]
                meta.update({slot:isin,"nome_"+slot:cat.loc[isin,"broker_name"],"famiglia_"+slot:families[f],
                             "cluster_"+slot:int(cl[f]),"posto_"+slot:int(np.flatnonzero(order==f)[0])+1})
            if pair:
                a,b=pair
                assert cl[a]>=0 and cl[b]>=0 and cl[a]!=cl[b] and ids[rep[a]]!=ids[rep[b]]
            changes.append(meta)
            for lag,y in enumerate(ys.T):
                obs=np.isfinite(y)&(rep>=0)
                pct=np.full(len(rep),np.nan)
                pct[obs]=(rankdata(y[obs])-.5)/obs.sum()
                complete=bool(pair) and np.isfinite(pct[list(pair)]).all()
                wins=int(sum(pct[list(pair)]>=.75)) if complete else np.nan
                loss=int(sum(pct[list(pair)]<.25)) if complete else np.nan
                ret=np.expm1(y[list(pair)]).mean() if pair else 0.
                events.append(dict(**meta,ritardo=lag,investito=bool(pair),completo=complete,vincenti=wins,
                    peggiori=loss,saldo=wins-loss,percentile=pct[list(pair)].mean() if pair else np.nan,rendimento=ret))
    for file,frame in (("SELEZIONI",pd.DataFrame(changes)),("COPERTURA",pd.DataFrame(coverage)),
                       ("ESITI",pd.DataFrame(events))):
        frame.to_csv(OUT/(file+".csv"),index=False,float_format="%.12g")
    df=pd.DataFrame(events)
    summary(df,models=("BASE","CURVA")).to_csv(OUT/"CONFRONTI.csv",index=False,float_format="%.12g")
    by=[]
    for (period,lag),group in df.groupby(["periodo","ritardo"]):
        cash=group.pivot(index="data",columns="modello",values="rendimento")
        common=cash.notna().all(axis=1)
        for mod in ("BASE","CURVA"):
            g=group[group.modello==mod]
            by.append(dict(periodo=period,ritardo=lag,modello=mod,mesi_previsti=len(g),mesi_investiti=g.investito.sum(),
                mesi_coppia_misurabile=g.completo.sum(),mesi_rendimento_appaiati=common.sum(),
                cumulato=(1+cash.loc[common,mod]).prod()-1 if common.all() else np.nan))
    pd.DataFrame(by).to_csv(OUT/"RENDIMENTI.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--prezzi",type=Path)
    run(cli.parse_args().prezzi)
