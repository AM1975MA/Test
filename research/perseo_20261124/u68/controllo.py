"""Verifica indipendente dei conteggi, della cronologia e del limite della rosa."""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.metrics import roc_auc_score

from probabilita import OUT, PARENT, load_panel, make_extras, design, fit, percentiles, scegli_coppia


def run(price_file=None):
    p=load_panel();dates=pd.DatetimeIndex(p["dates"])
    ends=pd.DatetimeIndex(p["end"]);known=pd.DatetimeIndex(p["known"])
    idx_of={d.strftime("%Y-%m-%d"):i for i,d in enumerate(dates)}
    records=pd.read_csv(OUT/"PREVISIONI.csv")
    rerank=pd.read_csv(OUT/"SCELTE_ROSA10.csv")
    base67=pd.read_csv(PARENT/"u67/results/ESITI.csv").query("modello=='BASE' and periodo!='NOV_PARZIALE'").set_index(["data","ritardo"])
    with np.load(PARENT/"u67/results/CLUSTER.npz") as s:
        groups=dict(zip(s["dates"],s["labels"],strict=True))
    for (date,lag),g in pd.concat([records,rerank],ignore_index=True).groupby(["data","ritardo"]):
        i=idx_of[date];r=p["representative"][i];v=r>=0
        assert len(set(r[v]))==v.sum()
        inv=pd.Series(np.flatnonzero(v),index=p["isin"][r[v]])
        realized=pd.Series(p["y"][i,:,lag]).where(v)
        ranks=(realized.rank()-.5)/realized.count()
        for row in g.itertuples():
            if not row.investito:
                assert pd.isna(row.A) and pd.isna(row.B);continue
            a,b=inv[[row.A,row.B]].to_numpy()
            assert a!=b and groups[date][a]!=groups[date][b] and min(groups[date][a],groups[date][b])>=0
            values=ranks.iloc[[a,b]]
            if values.notna().all():
                assert row.hit==values.ge(.75).sum() and row.completo
            if row.modello=="BASE":
                other=base67.loc[date,lag]
                assert (row.A,row.B)==(other.A,other.B)
    main=records.query("data>='2024' and ritardo==0 and modello=='PROB'").copy()
    main["hit_B"]=main.pct_B>=.75;main["hit_A"]=main.pct_A>=.75
    assert len(main)==34 and main.completo.all()
    actual=main.hit.sum()
    table=pd.read_csv(OUT/"TASSI.csv").query("periodo=='VERIFICA_34' and ritardo==0 and modello=='PROB'").iloc[0]
    assert actual==table.hit and main.hit.gt(0).sum()==table.almeno_uno_n
    # Verify the full eligible lookup independently, conserving ties of equal empirical return.
    roses=pd.read_csv(OUT/"ROSE_ORDINATE.csv")
    oracle=pd.read_csv(OUT/"ORACOLO_DETTAGLIO.csv")
    bydate=roses.groupby("data")
    for row in oracle.itertuples():
        g=bydate.get_group(row.data).sort_values("ordine_base").head(row.k)
        eligible=g.groupby("cluster").pct.max()
        if len(eligible)<2:
            assert not row.con_coppia
        else:
            assert int(eligible.nlargest(2).ge(.75).sum())==row.certi
    tab=pd.read_csv(OUT/"SCELTA_CONDIZIONE.csv")
    assert tab.scelta.sum()==1 and tab.loc[tab.scelta,"criterio"].iloc[0]==tab.criterio.max()
    assert pd.to_datetime(tab.ultimo_esito_visto).max()<pd.to_datetime(tab.limite_scelta).min()
    logs=pd.read_csv(OUT/"FIT.csv",parse_dates=["segnale","ultimo_esito"])
    assert (logs.ultimo_esito<logs.segnale).all() and logs.loc[logs.data>='2026-07-01',"ultimo_esito"].nunique()==1
    # Refit a historical decision using only a prefix, compare predictions and instrument identities.
    q=percentiles(p);xs,_=design(p);refits=[]
    for stamp in ("2024-01-02","2026-07-01"):
        j=idx_of[stamp]
        train=np.flatnonzero(ends[:j]<known[j])
        logit,boost=fit(xs[:j],q[:j,:,0],train)
        good=np.flatnonzero(p["representative"][j]>=0)
        prob=np.full(len(p["families"]),np.nan)
        prob[good]=(logit.predict_proba(xs[j,good])[:,1]+boost.predict_proba(xs[j,good])[:,1])/2
        order=good[np.lexsort((p["families"][good],-prob[good]))]
        pair,_=scegli_coppia(order,prob-.25,groups[stamp])
        row=main[main.data==stamp].iloc[0]
        np.testing.assert_array_equal(p["isin"][p["representative"][j,list(pair)]],[row.A,row.B])
        np.testing.assert_allclose(prob[list(pair)],[row.p_A,row.p_B],atol=1e-10)
        refits.append(stamp)
    # Explain where the remaining gap sits. Whole-list calibration and within-shortlist discrimination differ.
    diag=[]
    for stamp,g in roses.groupby("data"):
        g=g.dropna(subset=["pct"])
        winner=g.pct>=.75
        auc=roc_auc_score(winner,g.p) if winner.nunique()==2 else np.nan
        diag.append(dict(data=stamp,candidati=len(g),vincenti=winner.sum(),p_medio=g.p.mean(),auc_entro_rosa=auc))
    pd.DataFrame(diag).to_csv(OUT/"DISCRIMINAZIONE_ROSA.csv",index=False,float_format="%.12g")
    verified=[]
    if price_file:
        from tempfile import TemporaryDirectory
        import probabilita as source
        with TemporaryDirectory() as tmp:
            subset_indices=[idx_of[s] for s in refits]
            for j in subset_indices:
                local=dict(p)
                local["known"]=p["known"][j:j+1]
                local["representative"]=p["representative"][j:j+1]
                local["dates"]=p["dates"][j:j+1]
                with np.load(price_file) as zz:
                    tt=pd.DatetimeIndex(zz["dates"]).get_loc(known[j])+1
                    np.savez(Path(tmp)/"prefisso.npz",dates=zz["dates"][:tt],names=zz["names"],close=zz["close"][:tt])
                try:
                    source.OUT=Path(tmp);make_extras(local,Path(tmp)/"prefisso.npz")
                finally:
                    source.OUT=OUT
                with np.load(OUT/"FEATURE_EXTRA.npz") as full,np.load(Path(tmp)/"FEATURE_EXTRA.npz") as sub:
                    np.testing.assert_allclose(full["extra"][j],sub["extra"][0],equal_nan=True,atol=1e-7)
                verified.append(str(known[j].date()))
    qa=dict(refit_su_prefisso=refits,decisioni_controllate=len(records)+len(rerank),
            duplicati_per_coppia=0,cluster_ripetuti=0,prima_data_verifica=main.data.min(),
            ultima_data_verifica=main.data.max(),scelte_individuali_verifica=len(main)*2,hit=int(actual),
            sha256_pannello=hashlib.sha256((PARENT/"u64/results/PANNELLO_MENSILE.npz").read_bytes()).hexdigest())
    if verified:qa["prezzi_troncati_al_segnale"]=verified
    elif (OUT/"QA.json").exists():
        qa["prezzi_troncati_al_segnale"]=json.loads((OUT/"QA.json").read_text()).get("prezzi_troncati_al_segnale",[])
    (OUT/"QA.json").write_text(json.dumps(qa,indent=2)+"\n")
    print(json.dumps(qa))


if __name__=="__main__":
    cli=argparse.ArgumentParser()
    cli.add_argument("--prezzi",type=Path)
    run(cli.parse_args().prezzi)
