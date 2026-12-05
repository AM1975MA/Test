"""Common-candidate event audit, paired monthly contrasts and exact controls."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from conferma import MODELS, PROJECT
from valuta100 import PERIODS, paired


def read(p,name):
    return pd.read_csv(p/name)


def checks(m,full,short,ticker_first):
    rows=[]
    for f in ["segnali.csv.gz","scelte.csv.gz","nav.csv.gz","aperture.csv.gz","esiti.csv.gz"]:
        a=read(full/m,f)
        b=read(short/m,f)
        if f in ("nav.csv.gz","aperture.csv.gz"):
            last=b.data.max()
            a=a[a.data<last];b=b[b.data<last]
        elif f=="esiti.csv.gz":
            a=a[a.fine<=b.fine.dropna().max()];b=b[b.fine.notna()]
        else:
            a=a[a.origine<=b.origine.max()]
        pd.testing.assert_frame_equal(a.reset_index(drop=True),b.reset_index(drop=True),check_exact=True)
        rows.append((m,"prefisso "+f,len(b)))
    if ticker_first:
        sources=sorted((PROJECT/"u100"/"risultati").glob(f"punteggi_{m}_*.csv.gz"))
        score=pd.concat([pd.read_csv(x,usecols=["origine","ticker","neutra"]) for x in sources])
        candidates=read(full/m,"segnali.csv.gz")
        for day,g in candidates.groupby("origine"):
            all_names=score[score.origine==day].sort_values(["neutra","ticker"],ascending=[False,True])
            n=(len(all_names)+9)//10
            assert np.array_equal(g.ticker.to_numpy(),all_names.head(n).ticker.to_numpy())
            np.testing.assert_allclose(g.peso.to_numpy(), 1/n, atol=1e-14)
        rows.append((m,"decile individuale ricostruito senza colonne di cluster",len(candidates)))
        return rows
    old=read(PROJECT/"u100"/"risultati",m+"_nav.csv.gz").query('modello=="neutra" and scelta=="libera"')
    new=read(full/m,"nav.csv.gz").query('modello=="individuale"')
    cols=old.columns.difference(["modello","scelta"])
    pd.testing.assert_frame_equal(old[cols].reset_index(drop=True),new[cols].reset_index(drop=True),check_exact=True)
    rows.append((m,"NAV individuale identico a U100",len(old)))
    return rows


def process(full,short,out,ticker_first):
    out.mkdir(exist_ok=True,parents=True)
    ver=[];perf=[];comp=[];events=[];matched=[];monthly=[]
    for m in ["EU","USA","TR"]:
        ver.extend(checks(m,full,short,ticker_first))
        root=full/m
        for a,b in [("segnali.csv.gz","segnali"),("esiti.csv.gz","esiti"),("nav.csv.gz","nav")]:
            (out/(m+"_"+b+".csv.gz")).write_bytes((root/a).read_bytes())
        nav=read(root,"nav.csv.gz")
        scores=read(root,"esiti.csv.gz")
        assert np.isfinite(scores.rendimento.dropna()).all()
        op=read(root,"aperture.csv.gz")
        op["fine"]=op.groupby("modello").data.shift(-1)
        op["netto"]=op.groupby("modello").apertura.shift(-1)/op.apertura-1
        monthly.append(op.assign(mercato=m))
        for period in [*PERIODS,*map(str,range(2020,2027))]:
            if period.isdigit():
                months=op[op.data.str.startswith(period) & op.fine.notna()]
                interval=scores[scores.origine.str.startswith(period) & scores.fine.notna()]
            else:
                start,end=PERIODS[period]
                months=op[(op.data>=start)&(op.fine<=end)]
                interval=scores[(scores.origine>=start)&(scores.fine<=end)]
            totaldates=months.data.nunique()
            assert totaldates>0
            for mod,g in months.groupby("modello"):
                first,last=g.data.iloc[0],g.fine.iloc[-1]
                daily=nav[(nav.modello==mod)&(nav.data>=first)&(nav.data<last)]
                cumulative=(1+g.netto).prod()
                capital=np.r_[1.,daily.nav.to_numpy()/g.apertura.iloc[0],cumulative]
                cagr=cumulative**(365.2425/(pd.Timestamp(last)-pd.Timestamp(first)).days)-1
                dd=(capital/np.maximum.accumulate(capital)-1).min()
                perf.append((m,period,mod,len(g),cagr,dd,g.netto.mean(),daily.quota_cash.mean(),
                             daily.turnover.sum()/len(g),daily.acquisti_mancanti.sum(),daily.vendite_mancanti.sum()))
            wide=months.pivot(index="data",columns="modello",values="netto")
            for a,b in [("conferma_meta","individuale"),("conferma_meta","pari_esposizione"),
                        ("conferma_meta","solo_ticker"),("conferma_meta","mercato_esterno"),
                        ("veto","individuale"),("veto","conferma_meta"),("due_tratti","conferma_meta"),
                        ("due_tratti","individuale"),("solo_ingresso","individuale"),("solo_ingresso","pari_ingresso")]:
                comp.append((m,period,a,b,len(wide),*paired(wide[a],wide[b],3)))
            for state,g in interval.groupby("stato"):
                x=g.rendimento.dropna()
                amount=g.peso*g.rendimento
                events.append((m,period,state,len(g),len(x),len(g)-len(x),g.peso.sum()/totaldates,
                               (x>0).sum(),(x==0).sum(),(x<0).sum(),(x>0).mean(),x.mean(),
                               amount[amount>0].sum()/totaldates,-amount[amount<0].sum()/totaldates))
            # Compare the signals within the same dates; each date contributes a single observation.
            tab=interval[interval.stato.isin(["contrario","conferma"])].dropna(subset=["rendimento"]).copy()
            tab["successo"]=(tab.rendimento>0).astype(float)
            for k in ["rendimento","successo"]:
                w=tab.pivot_table(index="origine",columns="stato",values=k,aggfunc="mean").reindex(columns=["conferma","contrario"]).dropna()
                matched.append((m,period,k,len(w),w.conferma.mean(),w.contrario.mean(),*paired(w.conferma,w.contrario,3)))
    for name,rows,cols in [
        ("performance",perf,"mercato periodo modello mesi cagr maxdd media_netto cash_medio turnover_mensile acquisti_mancanti vendite_mancanti"),
        ("confronti",comp,"mercato periodo modello controllo mesi delta_mensile inf95 sup95"),
        ("diagnosi",events,"mercato periodo stato candidati esiti mancanti peso_medio positivi piatti negativi quota_positivi ritorno_medio contributo_rialzi_mese contributo_perdite_mese"),
        ("date_appaiate",matched,"mercato periodo misura mesi_misti conferma contrario differenza inf95 sup95"),
        ("verifiche",ver,"mercato controllo righe")]:
        pd.DataFrame(rows,columns=cols.split()).to_csv(out/(name+".csv"),index=False,float_format="%.12g")
    pd.concat(monthly,ignore_index=True).to_csv(out/"rendimenti_mensili.csv.gz",index=False,float_format="%.13g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ["full","short","out"]:
        p.add_argument(arg,type=Path)
    p.add_argument("--ticker-prima",action="store_true")
    a=p.parse_args()
    process(a.full,a.short,a.out,a.ticker_prima)
