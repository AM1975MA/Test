"""Supplementary leave-one-universe-out decision. Run in the U60 price workspace."""
import argparse
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from review62 import ROOT, HERE, CUTOFF, MARKETS, log_basket, prices

ROLES = ["A", "B"]


def starting_pairs(market, inputs):
    if market=="EU":
        f=pd.read_csv(ROOT/"u56/results/COPERTURA_RANKING_U44.csv",parse_dates=["date"])
        return {r.date:(r.first,r.second) for r in f.itertuples()}
    if market=="TR":
        f=pd.read_csv(ROOT/"u59/results/COPERTURA_U51.csv",parse_dates=["date"])
        return {r.date:tuple(r.targets_u44.split("|")) for r in f.itertuples()}
    state,=Path("review_src/u19_raw").rglob("USA149_ORIGINAL_STATE.npz")
    with np.load(state) as z:
        assert pd.Timestamp(z["dates"][-1])==CUTOFF
        pairs={CUTOFF:tuple(str(z["tickers"][z[c][0,-1]]) for c in ("d1","d2"))}
    source,=inputs.rglob("PERSEO_U43_VERIFICA_DOPO_LUGLIO_20261127.zip")
    with ZipFile(source) as z:
        signals=pd.read_csv(z.open("perseo_u43/results/SIGNALS.csv"),parse_dates=["execution"])
        pairs.update({r.execution:(r.ticker1,r.ticker2) for r in signals.query("market=='USA'").itertuples()})
    source,=inputs.rglob("PERSEO_U44_VETO_ECONOMICO_USA_20261128.zip")
    with ZipFile(source) as z:
        actions=pd.read_csv(z.open("u44_veto/results/AZIONI.csv"),parse_dates=["date"])
    for r in actions.query("cost==15 and phase=='POST_LUGLIO' and model=='RICCO'").itertuples():
        a,b=pairs[r.date]
        assert b==r.original
        pairs[r.date]=(a,r.ticker)
    return pairs


def build_panel(inputs, cache):
    picks=pd.read_csv(ROOT/"u61/results/SCELTE.csv.gz",parse_dates=["date"])
    archived=pd.read_csv(ROOT/"u61/results/MESI.csv",parse_dates=["date"]).set_index(["market","date","lag"])
    top=pd.read_csv(ROOT/"u60/results/TOP10.csv",parse_dates=["date","end","known"])
    rows=[]
    for market in MARKETS:
        g=picks.query("market==@market and method=='U44_TITOLARI'")
        old=g.pivot(index="date",columns="role",values="ticker")
        pairs={date:tuple(row[ROLES]) for date,row in old.iterrows()}
        pairs.update(starting_pairs(market,inputs))
        d,n,op,_=prices(market,inputs,cache)
        idx=pd.Index(n)
        for date,block in top[top.market.eq(market)].groupby("date"):
            native=block.sort_values("rank").ticker.tolist()
            assert block.known.max()<date
            plan=pairs.get(date,())
            usable=len(plan)==2 and len(set(plan))==2
            same=usable and set(plan)==set(native[:2])
            group=len(set(plan)&set(native)) if usable else -1
            end=block.end.iloc[0]
            for lag in (0,1):
                i,j=d.get_loc(date)+lag,d.get_loc(end)+lag
                g=op[j]/op[i]
                if usable:
                    ids=idx.get_indexer(plan)
                    assert min(ids)>=0
                    selected=log_basket(g[ids])
                else:
                    selected=np.nan
                alt=log_basket(g[idx.get_indexer(native[:2])])
                ref=archived.loc[(market,date,lag)]
                np.testing.assert_allclose(ref.NATIVO_PAIR,alt,atol=1e-12,equal_nan=True)
                if date<CUTOFF:
                    np.testing.assert_allclose(ref.U44_TITOLARI_PAIR,selected,atol=1e-12,equal_nan=True)
                rows.append(dict(market=market,date=date,end=end,period="STORIA" if date<CUTOFF else "ESTENSIONE",
                                 month=date.to_period("M").strftime("%Y-%m"),lag=lag,target="|".join(plan),
                                 native="|".join(native[:2]),members=len(plan),usable=usable,same=same,
                                 bucket=group,label=0. if same and np.isfinite(alt) else alt-selected))
    return pd.DataFrame(rows)


def signals(panel):
    examples=panel[(panel.lag==0)&panel.usable&~panel.same&panel.label.notna()]
    out=[]
    for r in panel[panel.lag==0].itertuples():
        cutoff=min(CUTOFF,r.date)
        eligible=examples[(examples.market!=r.market)&(examples.end<cutoff)&(examples.bucket==r.bucket)]
        sample=eligible.groupby("month").label.mean()
        sufficient=r.usable and not r.same and len(sample)>=12
        estimate=sample.median()
        out.append(dict(market=r.market,date=r.date,n_train_months=len(sample),eligible=sufficient,
                        last_train_end=eligible.end.max(),median_train=estimate,
                        adopt=bool(sufficient and estimate>np.log1p(.003))))
    return pd.DataFrame(out)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--inputs",type=Path,required=True)
    parser.add_argument("--cache",type=Path,default=Path("cache_tr"))
    args=parser.parse_args()
    panel=build_panel(args.inputs,args.cache)
    decisions=signals(panel)
    # Future labels must be irrelevant for decisions already made and for the frozen extension.
    for date in [pd.Timestamp("2021-07-01"),pd.Timestamp("2024-01-02"),CUTOFF]:
        mutated=panel.copy()
        mutated.loc[mutated.end>=date,"label"]=-99.
        repeat=signals(mutated)
        prior=decisions.date.le(date) if date<CUTOFF else np.ones(len(decisions),dtype=bool)
        pd.testing.assert_frame_equal(decisions.loc[prior].reset_index(drop=True),repeat.loc[prior].reset_index(drop=True))
    assert ((decisions.last_train_end.isna())|(decisions.last_train_end<decisions.date)).all()
    panel=panel.merge(decisions,on=["market","date"],validate="many_to_one")
    panel["edge"]=panel.label.where(panel.adopt,0.).where(panel.label.notna())
    panel.to_csv(HERE/"results/SCELTA_LOCALE_MESI.csv",index=False,float_format="%.10g")
    stats=[]
    for (market,period,lag),g in panel.groupby(["market","period","lag"]):
        y=g.edge.dropna()
        change=g[g.adopt]
        obs=change.edge.dropna()
        stats.append(dict(market=market,period=period,lag=lag,dates=len(g),two=int(g.usable.sum()),
                          comparable=len(y),disagreement=int((g.usable&~g.same).sum()),
                          informed=int(g.eligible.sum()),adopt=len(change),adopt_measured=len(obs),
                          wins=int((obs>0).sum()),edge=y.mean(),edge_on_changes=obs.mean(),
                          omit_best3=y.sort_values().iloc[:-3].mean() if period=="STORIA" else np.nan,
                          always_local=g.label.mean()))
    pd.DataFrame(stats).to_csv(HERE/"results/SINTESI_SCELTA_LOCALE.csv",index=False,float_format="%.10g")


if __name__=="__main__":
    main()
