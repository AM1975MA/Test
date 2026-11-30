"""Verifica indipendente delle graduatorie, delle coppie selezionate e dei casi di veto."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering
from scipy.spatial.distance import pdist, squareform

from valuta import OUT, U66, panels
from veto import scegli_coppia


def check_guards():
    def choose(scores,clusters):
        scores=np.array(scores,dtype=float)
        return scegli_coppia(np.arange(len(scores)),scores,np.array(clusters))[0]
    assert choose([.3,.2],[0,1])==(0,1)
    assert choose([.3,.2,.1],[0,0,1])==(0,2)
    assert choose([.3,.2,-.1],[0,0,1])==()
    assert choose([.3,.2,.1],[-1,0,1])==(1,2)
    assert choose([.3,.2],[0,-1])==()
    assert choose([.3,.2],[0,0])==()
    assert choose(np.ones(13),[0]*12+[1])==()
    assert choose([np.nan,.2,.1],[0,1,2])==(1,2)


def independent_clusters(rows,names,labels,prices):
    sample=["2021-10-01","2026-09-01","2026-11-02"]
    with np.load(prices) as src:
        days=pd.DatetimeIndex(src["dates"])
        close=src["close"]
        np.testing.assert_array_equal(src["names"],names)
    for date in sample:
        known,rep,_,_=rows[date]
        idx=days.get_loc(known)
        assert np.all(days[idx-126:idx+1]<pd.Timestamp(date))
        candidates=np.flatnonzero(rep>=0)
        data=close[idx-126:idx+1,rep[candidates]]
        ret=np.diff(np.log(data),axis=0)
        valid=(np.isfinite(ret).sum(axis=0)>=100)&(np.nanstd(ret,axis=0,ddof=1)>1e-6)&np.any(np.isfinite(data[-3:]),axis=0)
        candidates=candidates[valid]
        obs=ret[:,valid]
        perm=sorted(range(len(candidates)),key=lambda j:hashlib.sha256(np.nan_to_num(obs[:,j],nan=1e9).tobytes()).digest())
        candidates=candidates[perm]
        obs=obs[:,perm]
        normalized=np.nan_to_num(obs-np.nanmean(obs,axis=0))
        normalized/=np.linalg.norm(normalized,axis=0)
        dist=squareform(pdist(normalized.T,"sqeuclidean")*.5)
        alternate=AgglomerativeClustering(n_clusters=None,metric="precomputed",linkage="complete",
                                         distance_threshold=.2).fit_predict(dist)
        primary=labels[date][candidates]
        # Numerical group identifiers may differ. Equivalence is pairwise membership.
        np.testing.assert_array_equal(primary[:,None]==primary,alternate[:,None]==alternate)
    return sample


def run(prices=None):
    check_guards()
    rows,ids,families=panels()
    with np.load(OUT/"CLUSTER.npz") as s:
        labels=dict(zip(s["dates"],s["labels"],strict=True))
    fits=pd.read_csv(U66/"FIT_CURVA.csv",float_precision="round_trip").set_index(["data","modello"])
    selections=pd.read_csv(OUT/"SELEZIONI.csv")
    events=pd.read_csv(OUT/"ESITI.csv").set_index(["data","modello","ritardo"])
    for row in selections.itertuples():
        known,rep,x,ys=rows[row.data]
        assert known<pd.Timestamp(row.data)
        cl=labels[row.data]
        fit=fits.loc[(row.data,row.modello)]
        if row.modello=="CURVA":
            x=np.column_stack([x]+[2*np.maximum(x-k,0) for k in (-.25,0.,.25)])
        weights=np.array([fit[f"w{i}"] for i in range(x.shape[1])])
        score=x@weights
        ix=sorted(np.flatnonzero((rep>=0)&(cl>=0)),key=lambda j:(-score[j],families[j]))
        choice=[]
        if len(ix)>=2:
            corr_first=ix[0]
            options=[j for j in ix[1:12] if cl[j]!=cl[corr_first] and (j==ix[1] or score[j]>0)]
            if options:
                choice=[corr_first,options[0]]
        if not choice:
            assert pd.isna(row.A) and pd.isna(row.B)
            continue
        a,b=choice
        assert (ids[rep[a]],ids[rep[b]])==(row.A,row.B)
        assert (row.cluster_A,row.cluster_B)==(cl[a],cl[b])
        assert row.cluster_A!=row.cluster_B and row.famiglia_A!=row.famiglia_B
        for lag,returns in enumerate(ys.T):
            saved=events.loc[(row.data,row.modello,lag)]
            s=pd.Series(returns).where(rep>=0)
            ranks=(s.rank()-.5)/s.count()
            selected=ranks.iloc[choice]
            if selected.notna().all():
                assert (saved.vincenti,saved.peggiori)==((selected>=.75).sum(),(selected<.25).sum())
            np.testing.assert_allclose(np.expm1(s.iloc[choice]).mean(skipna=False),saved.rendimento,
                                       atol=1e-10,equal_nan=True)
    bydate=pd.read_csv(OUT/"COPERTURA.csv")
    qa=dict(date=len(labels),selezioni=len(selections),coppie_selezionate=int(selections.B.notna().sum()),
            stessa_famiglia=int((selections.famiglia_A==selections.famiglia_B).sum()),
            stesso_cluster=int((selections.cluster_A==selections.cluster_B).sum()),
            candidati_senza_cluster=int((bydate.candidati-bydate.classificati).sum()),
            esiti_verificati=len(events),casi_limite_verificati=8,
            violazioni_U66=selections.groupby("modello").violazione_precedente.sum().to_dict(),
            differenze_da_primo_cluster_diverso=int(selections.diversa_da_ricerca_illimitata.sum()))
    if prices:
        qa["cluster_verificati_con_sklearn"]=independent_clusters(rows,ids,labels,prices)
    elif (OUT/"QA.json").exists():
        old=json.loads((OUT/"QA.json").read_text())
        if "cluster_verificati_con_sklearn" in old:
            qa["cluster_verificati_con_sklearn"]=old["cluster_verificati_con_sklearn"]
    (OUT/"QA.json").write_text(json.dumps(qa,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(qa))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--prezzi",type=Path)
    run(cli.parse_args().prezzi)
