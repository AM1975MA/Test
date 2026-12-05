"""Measure confirmation after the completely frozen U100 individual decision."""
from pathlib import Path
import argparse
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0,str(PROJECT/"u100"))
from rischio import History, calendar
from conto import simulate

MODELS = ["individuale","conferma_meta","veto","due_tratti","pari_esposizione","solo_ticker","mercato_esterno","solo_ingresso","pari_ingresso"]


def source_tables(market, earlier, ticker_first):
    if earlier is None:
        root = PROJECT/"u100"/"risultati"
        files = sorted(root.glob(f"punteggi_{market}_*.csv.gz"))
        roster = pd.concat([pd.read_csv(x,usecols=["origine","ticker","cluster","neutra"]) for x in files],ignore_index=True)
        path_choices = root/f"{market}_scelte.csv.gz"
    else:
        roster = pd.read_csv(earlier/market/"ranking.csv.gz",usecols=["origine","ticker","cluster","neutra"])
        path_choices = earlier/market/"scelte.csv.gz"
    if ticker_first:
        parts=[]
        for _,g in roster.groupby("origine",sort=True):
            assert g.neutra.notna().all()
            chunk=g.sort_values(["neutra","ticker"],ascending=[False,True]).head(int(np.ceil(len(g)/10))).copy()
            chunk["peso"]=1/len(chunk)
            parts.append(chunk)
        choices=pd.concat(parts,ignore_index=True)
    else:
        choices=pd.read_csv(path_choices).query('modello == "neutra" and scelta == "libera"').copy()
    for data in [roster,choices]:
        data["origine"] = pd.to_datetime(data.origine)
    return roster,choices


def median(values, ids):
    return float(np.median(values[ids])) if len(ids) else np.nan


def measure(hist, day, roster, picked):
    t = hist.dates.get_loc(day)-1
    assert t>=21 and hist.dates[t]<day and picked.ticker.is_unique
    ids = hist.tickers.get_indexer(roster.ticker)
    assert np.all(ids>=0) and len(np.unique(hist.family[ids]))==len(ids)
    labels = roster.cluster.to_numpy()
    pos = pd.Index(roster.ticker).get_indexer(picked.ticker)
    assert np.all(pos>=0) and np.array_equal(labels[pos],picked.cluster.to_numpy())
    window = hist.log[t-21:t+1,ids]
    complete = np.isfinite(window).all(axis=0)
    total,early,late = window[-1]-window[0], window[-6]-window[0], window[-1]-window[-6]
    rows = []
    for row,j in zip(picked.itertuples(),pos):
        family = hist.family[ids[j]]
        peers = np.flatnonzero((labels==row.cluster)&complete&(hist.family[ids]!=family))
        other = np.flatnonzero((labels!=row.cluster)&complete)
        enough = len(peers)>=2
        a,b,c = (median(v,peers) if enough else np.nan for v in (total,early,late))
        idx = ids[peers]
        assert not np.any(hist.family[idx]==family)
        rows.append((day,hist.dates[t],row.ticker,row.cluster,row.peso,len(peers),
                     "|".join(hist.tickers[idx]),a,b,c,total[j],median(total,other) if len(other)>=2 else np.nan))
    return pd.DataFrame(rows,columns="origine conosciuto ticker cluster peso pari ticker_pari cluster21 primo16 ultimo5 proprio21 mercato21".split())


def weights(g, admitted):
    g=g.copy()
    x=g.cluster21
    avail=x.notna()
    contrary=avail & x.le(0)
    g["stato"]=np.select([contrary,avail],["contrario","conferma"],default="indisponibile")
    g["individuale"]=g.peso
    g["conferma_meta"]=g.peso*np.where(contrary,.5,1.)
    g["veto"]=g.peso*np.where(contrary,0.,1.)
    tratti=g.primo16.gt(0).astype(int)+g.ultimo5.gt(0).astype(int)
    g["due_tratti"]=g.peso*np.where(avail,.5+.25*tratti,1.)
    factor=g.loc[avail,"conferma_meta"].sum()/g.loc[avail,"peso"].sum() if avail.any() else 1.
    g["pari_esposizione"]=g.peso*np.where(avail,factor,1.)
    for col,name in [("proprio21","solo_ticker"),("mercato21","mercato_esterno")]:
        g[name]=g.peso*np.where(avail & g[col].le(0),.5,1.)
    assert np.isclose(g.conferma_meta.sum(),g.pari_esposizione.sum(),atol=2e-13)
    held=g.ticker.isin(admitted)
    fresh=(~held)&avail
    defer=(~held)&contrary
    g["decisione_ingresso"]=np.select([held,defer,~avail],["prosecuzione","rinvio","ammissione_senza_pari"],default="ammissione_confermata")
    g["solo_ingresso"]=g.peso*np.where(defer,0.,1.)
    factor=g.loc[fresh,"solo_ingresso"].sum()/g.loc[fresh,"peso"].sum() if fresh.any() else 1.
    g["pari_ingresso"]=g.peso*np.where(fresh,factor,1.)
    assert np.isclose(g.solo_ingresso.sum(),g.pari_ingresso.sum(),atol=2e-13)
    for k in MODELS:
        assert g[k].between(0,g.peso).all()
        assert np.array_equal(g.loc[~avail,k],g.loc[~avail,"peso"])
    return g


def run(market,cache,out,end,earlier,ticker_first):
    hist=History(market,cache,end)
    roster,choices=source_tables(market,earlier,ticker_first)
    choices=choices[choices.origine<=hist.dates[-1]]
    by_day={day:g for day,g in roster.groupby("origine")}
    signals=[]
    admitted=set()
    for day,picks in choices.groupby("origine",sort=True):
        assert np.isclose(picks.peso.sum(),1.)
        decided=weights(measure(hist,day,by_day[day],picks),admitted)
        admitted=set(decided.loc[decided.solo_ingresso>0,"ticker"])
        signals.append(decided)
    signals=pd.concat(signals,ignore_index=True)
    dest=out/market
    dest.mkdir(parents=True,exist_ok=True)
    signals.to_csv(dest/"segnali.csv.gz",index=False,float_format="%.15g")
    trades=signals.drop(columns="peso").melt(id_vars=["origine","ticker","cluster"],value_vars=MODELS,var_name="modello",value_name="peso")
    trades["scelta"]="conferma"
    # Retain zero weights so a month with every candidate rejected remains an explicit sell order.
    trades.to_csv(dest/"scelte.csv.gz",index=False,float_format="%.15g")
    with np.load(cache/(market+".npz")) as f:
        opening=f["open"][:len(hist.dates)]
    simulate(hist,opening,market,dest)
    schedule=calendar(market,hist.dates)
    ends=dict(zip(schedule[:-1],schedule[1:]))
    scores=signals[["origine","ticker","peso","stato"]].copy()
    scores["fine"]=scores.origine.map(ends)
    scores["rendimento"]=np.nan
    ok=scores.fine.notna()
    i=hist.tickers.get_indexer(scores.loc[ok,"ticker"])
    start=hist.dates.get_indexer(scores.loc[ok,"origine"])
    finish=hist.dates.get_indexer(scores.loc[ok,"fine"])
    scores.loc[ok,"rendimento"]=opening[finish,i]/opening[start,i]-1
    scores.to_csv(dest/"esiti.csv.gz",index=False,float_format="%.15g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market",choices=["EU","USA","TR"])
    p.add_argument("cache",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("end")
    p.add_argument("--u100-troncata",type=Path)
    p.add_argument("--ticker-prima",action="store_true")
    a=p.parse_args()
    run(a.market,a.cache,a.out,a.end,a.u100_troncata,a.ticker_prima)
