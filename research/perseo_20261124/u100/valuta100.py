"""Paired date aggregation and verification on the original U99 and truncated input."""
from pathlib import Path
import argparse
import gzip
import zipfile
import numpy as np
import pandas as pd
from scipy.stats import rankdata
from gruppi import LOCAL, JOINT
from rischio import PROJECT

MODELS=LOCAL+JOINT
PAIRS=[("rms","senza_rischio"),("centrata","rms"),("neutra","centrata"),("neutra","rms"),
       ("gruppo","neutra"),("interno","gruppo"),("interno","neutra"),("interno","placebo"),("specifico","interno"),("specifico","neutra")]
PERIODS={"sviluppo":("2020-01-01","2023-12-31"),"verifica":("2024-01-01","2026-11-02"),"intero":("2020-01-01","2026-11-02")}


def paired(a,b,block,metric="difference"):
    a,b=np.asarray(a),np.asarray(b)
    ok=np.isfinite(a)&np.isfinite(b)
    a,b=a[ok],b[ok]
    if len(a)==0:
        return (np.nan,)*3
    n=len(a)
    start=np.random.default_rng(10043).integers(n,size=(5000,(n+block-1)//block,1))
    take=((start+np.arange(block))%n).reshape(5000,-1)[:,:n]
    if metric=="reduction":
        point=1-a.mean()/b.mean()
        bootstrap=1-a[take].mean(axis=1)/b[take].mean(axis=1)
    else:
        d=a-b;point=d.mean();bootstrap=d[take].mean(axis=1)
    return point,*np.quantile(bootstrap,[.025,.975])


def ic(a,b):
    if len(a)<3 or np.ptp(a)<1e-14 or np.ptp(b)<1e-14:
        return np.nan
    x,y=rankdata(a),rankdata(b)
    x-=x.mean();y-=y.mean()
    return x@y/(np.linalg.norm(x)*np.linalg.norm(y))


def by_date(ranking,dates,names,close):
    rows=[]
    for day,g in ranking.groupby("origine"):
        if pd.isna(g.fine.iloc[0]):
            continue
        result=g.esito.to_numpy()
        valid=np.isfinite(result)
        if valid.sum()<8:
            continue
        t=dates.get_loc(day)-1
        ix=names.get_indexer(g.ticker)
        momentum=np.log(close[t,ix]/close[t-63,ix])
        pct=pd.Series(momentum).rank(pct=True).to_numpy()
        hi=dict(zip(g.ticker,pct>.8))
        yield day,hi
        cl=g.cluster.to_numpy()
        groups=[np.flatnonzero(cl==c) for c in np.unique(cl)]
        active=[idx for idx in groups if (len(idx)>=3 and valid[idx].sum()>=3)]
        for model in MODELS:
            score=g[model].to_numpy()
            rics=[];spreads=[];hits=[]
            for ids in active:
                j=ids[valid[ids]]
                v=ic(score[j],result[j])
                # Constant scores define a tie and give zero rank information.
                rics.append(0. if np.isnan(v) else v)
                top=ids[np.lexsort((g.ticker.to_numpy()[ids],-score[ids]))[0]]
                if valid[top]:
                    spreads.append(result[top]-result[j].mean())
                    threshold=np.sort(result[j])[-max(1,int(np.ceil(len(j)/4)))]
                    hits.append(float(result[top]>=threshold))
            rows.append((day,g.fine.iloc[0],model,len(g),valid.sum(),len(groups),len(active),
                         len(spreads),ic(score[valid],result[valid]),np.mean(rics) if rics else np.nan,
                         np.mean(spreads) if spreads else np.nan,np.mean(hits) if hits else np.nan))
    yield None,pd.DataFrame(rows,columns="origine fine modello famiglie esiti cluster gruppi_valutati vincitori_valutati ic ic_interno extra_interno quartile".split())


def verify(full,short,m):
    checks=[]
    for f in ["impronte.csv","esposizione.csv","scelte.csv.gz","rischio.csv.gz"]:
        a=pd.read_csv(full/m/f);b=pd.read_csv(short/m/f)
        col="fine" if f=="rischio.csv.gz" else "origine"
        a=a[a[col]<=b[col].max()]
        pd.testing.assert_frame_equal(a.reset_index(drop=True),b,check_exact=True)
        checks.append((m,f,len(b)))
    old=PROJECT/"u99"/"risultati"/f"dettaglio_{m}.zip"
    with zipfile.ZipFile(old) as z:
        old=pd.read_csv(z.open("origini.csv.gz"),compression="gzip").query('metodo=="vol21"')
    new=pd.read_csv(full/m/"rischio.csv.gz").query('origine>="2024-01-01"')
    for a,b in [("origine","origine"),("n","famiglie"),("u99_appresa","errore_vol"),("u99_persistenza","persistenza_vol")]:
        np.testing.assert_array_equal(new[a].to_numpy(),old[b].to_numpy())
    checks.append((m,"U99 per data",len(old)))
    # Last short-file rebalance is intentionally terminal; compare all earlier common NAVs.
    a=pd.read_csv(full/m/"nav.csv.gz");b=pd.read_csv(short/m/"nav.csv.gz")
    last=b.data.max()
    a=a[a.data<last];b=b[b.data<last]
    pd.testing.assert_frame_equal(a.reset_index(drop=True),b.reset_index(drop=True),check_exact=True)
    checks.append((m,"NAV giornaliero preterminale",len(b)))
    return checks


def eval_all(full,short,cache,out):
    out.mkdir(exist_ok=True,parents=True)
    checks=[];risk=[];drift=[];diag=[];rank_stats=[];deltas=[];economics=[];monthly=[]
    for m in ["EU","USA","TR"]:
        checks.extend(verify(full,short,m))
        d=pd.read_csv(full/m/"rischio.csv.gz")
        bias=pd.read_csv(full/m/"bias.csv.gz")
        exposure=pd.read_csv(full/m/"esposizione.csv")
        allr=pd.read_csv(full/m/"ranking.csv.gz",parse_dates=["origine","fine"])
        with np.load(cache/(m+".npz")) as f:
            dates=pd.DatetimeIndex(f["dates"]);names=pd.Index(f["names"]);close=f["close"]
        # Annual partitions retain the actual roster and scores for every cluster and family.
        for year,g in allr.groupby(allr.origine.dt.year):
            g.to_csv(out/f"punteggi_{m}_{year}.csv.gz",index=False,float_format="%.12g",date_format="%Y-%m-%d")
        flags={}
        for day,data in by_date(allr,dates,names,close):
            if day is None:
                ranks=data
            else:
                flags[day]=data
        choice=pd.read_csv(full/m/"scelte.csv.gz",parse_dates=["origine"])
        choice["alto_momentum"]=[flags.get(day,{}).get(t,np.nan) for day,t in zip(choice.origine,choice.ticker)]
        choice["peso_alto"]=choice.alto_momentum.astype(float)*choice.peso
        choice=choice.groupby(["origine","modello","scelta"]).peso_alto.sum(min_count=1).reset_index()
        nav=pd.read_csv(full/m/"nav.csv.gz",parse_dates=["data"])
        op=pd.read_csv(full/m/"aperture.csv.gz",parse_dates=["data"])
        op["fine"]=op.groupby(["modello","scelta"]).data.shift(-1)
        op["netto"]=op.groupby(["modello","scelta"]).apertura.shift(-1)/op.apertura-1
        # The realized ranks and portfolio returns are evaluated independently.
        ranks.assign(origine=ranks.origine.dt.date,fine=ranks.fine.dt.date).to_csv(out/f"ranking_mensile_{m}.csv.gz",index=False,float_format="%.10g")
        op.to_csv(out/f"rendimenti_mensili_{m}.csv.gz",index=False,float_format="%.12g")
        for period,(start,end) in PERIODS.items():
            rw=d[(d.origine>=start)&(d.fine<=end)]
            for a,b in [("centrata_appresa","centrata_persistenza"),("centrata_miscela","centrata_persistenza"),
                        ("centrata_appresa","rms_appresa"),("centrata_miscela","rms_miscela"),
                        ("centrata_persistenza","rms_persistenza")]:
                risk.append((m,period,a,b,len(rw),rw.n.sum(),rw[a].mean(),rw[b].mean(),*paired(rw[a],rw[b],13,"reduction")))
            for k,g in bias[(bias.origine>=start)&(bias.origine<=end)].groupby("gruppo"):
                drift.append((m,period,k,len(g),g.eccesso21.mean(),g.eccesso63.mean()))
            ex=exposure[(exposure.origine>=start)&(exposure.origine<=end)]
            diag.append((m,period,len(ex),ex.famiglie.mean(),ex.cluster.mean(),ex.coperte.sum()/ex.famiglie.sum(), ex.famiglie_storia_specifica.sum()/ex.famiglie.sum(),
                         ex.corr_rms.mean(),ex.corr_centrata.mean(),ex.corr_neutra.abs().max(),ex.top_rms.mean(),ex.top_neutra.mean()))
            r=ranks[(ranks.origine>=start)&(ranks.fine<=end)]
            for model,g in r.groupby("modello"):
                rank_stats.append((m,period,model,len(g),g.famiglie.sum(),g.esiti.sum(),g.gruppi_valutati.sum(),
                                   g.ic.mean(),g.ic_interno.mean(),g.extra_interno.mean(),g.quartile.mean()))
            for a,b in PAIRS:
                for key in ["ic","ic_interno","extra_interno","quartile"]:
                    w=r.pivot(index="origine",columns="modello",values=key)
                    deltas.append((m,period,key,a,b,w[[a,b]].dropna().shape[0],*paired(w[a],w[b],3)))
            monthly_op=op[(op.data>=start)&(op.fine<=end)].dropna(subset="netto")
            for (model,kind),g in monthly_op.groupby(["modello","scelta"]):
                first,last=g.data.iloc[0],g.fine.iloc[-1]
                days=(last-first).days
                daily=nav[(nav.modello==model)&(nav.scelta==kind)&(nav.data>=first)&(nav.data<last)].copy()
                change=(1+g.netto).prod()
                path=np.r_[1.,daily.nav.to_numpy()/g.apertura.iloc[0],change]
                dd=(path/np.maximum.accumulate(path)-1).min()
                subset=choice[(choice.modello==model)&(choice.scelta==kind)&choice.origine.isin(g.data)]
                economics.append((m,period,model,kind,len(g),change**(365.2425/days)-1,dd,g.netto.mean(),g.netto.std(),
                              daily.turnover.sum()/len(g),daily.costi.sum(),daily.posizioni.mean(),daily.quota_cash.mean(),
                              daily.acquisti_mancanti.sum(),daily.vendite_mancanti.sum(),daily.staleness_massima.max(),subset.peso_alto.mean()))
            for kind,g in monthly_op.groupby("scelta"):
                w=g.pivot(index="data",columns="modello",values="netto")
                for a,b in PAIRS:
                    deltas.append((m,period,"netto_"+kind,a,b,len(w),*paired(w[a],w[b],3)))
        # Save eligible-order lineage and daily NAV without duplicate price feeds.
        for filename in ["scelte.csv.gz","impronte.csv","nav.csv.gz","rischio.csv.gz","esposizione.csv"]:
            source=full/m/filename
            dest=out/(m+"_"+filename)
            dest.write_bytes(source.read_bytes())
    for name,rows,cols in [
        ("rischio",risk,"mercato periodo modello controllo date esempi errore_modello errore_controllo riduzione inf95 sup95"),
        ("inflazione_rms",drift,"mercato periodo quintile date inflazione21 inflazione63"),
        ("esposizioni",diag,"mercato periodo date famiglie_medie cluster_medi copertura_congiunta copertura_storia_specifica corr_rms_mom63 corr_centrata_mom63 massima_corr_neutra media_rms_quintile_alto media_neutra_quintile_alto"),
        ("ranking",rank_stats,"mercato periodo modello date episodi esiti gruppi_mese ic ic_interno extra_interno quartile"),
        ("confronti",deltas,"mercato periodo misura modello controllo date delta inf95 sup95"),
        ("allocazione",economics,"mercato periodo modello scelta mesi cagr maxdd media_netto sd_netto turnover_mensile costi_sommati posizioni_medie quota_cash acquisti_saltati vendite_illiquide staleness_massima quota_scelta_momentum_alto"),
        ("verifiche",checks,"mercato controllo righe")]:
        pd.DataFrame(rows,columns=cols.split()).to_csv(out/(name+".csv"),index=False,float_format="%.12g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ["full","short","cache","out"]:
        p.add_argument(arg,type=Path)
    a=p.parse_args()
    eval_all(a.full,a.short,a.cache,a.out)
