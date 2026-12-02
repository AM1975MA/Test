"""One protocol for early reinvestment of the existing U75 reserve."""
import argparse
from pathlib import Path
import sys
import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent
OUT=HERE/"results"
COMPRESS={"method":"gzip","mtime":0}
START=pd.Timestamp("2022-01-01")


def estimates(base,cache,cut=None):
    from ml import panel_for, FEATURES, predict
    panels=[]
    for name,g in base.query("bps==15").groupby("market"):
        g=g.set_index("date").loc[:cut]
        frame=panel_for(g.core,name,cache).set_index("date")
        r=np.log(g.core.shift(-5)/g.core)
        index_return=np.log(g.benchmark.shift(-5)/g.benchmark)
        # Reuse the two-output estimator. Here the two labels are core/cash and core/index.
        frame["exit10"]=r
        frame["enter3"]=r-index_return
        frame["maturity"]=pd.Series(g.index,index=g.index).shift(-5)
        panels.append(frame.reset_index())
    panel=pd.concat(panels,ignore_index=True)
    valid=panel[FEATURES].notna().all(axis=1)
    hist=panel.loc[valid&panel[["exit10","enter3"]].notna().all(axis=1)]
    scored=panel[valid&(panel.date>=START)]
    fits=[]
    for month,test in scored.groupby(scored.date.dt.to_period("M")):
        train=hist[hist.maturity<month.start_time]
        assert train.maturity.max()<test.date.min() and len(train)>=100
        panel.loc[test.index,["vs_cash","vs_index"]]=predict(train,test,False)
        fits.append((month.start_time,train.maturity.max(),len(train),len(test)))
    panel=panel.rename(columns={"exit10":"outcome_cash","enter3":"outcome_index"})
    return panel,fits


def schedule(rows,scores,policy):
    weights={}
    last=(1.,0.)
    prev_target=(1.,0.)
    start=None
    bought=False
    pending=False
    for i,r in enumerate(rows.itertuples()):
        w=(r.risk_weight,r.index_weight)
        if w!=last:
            start=i
            bought=False
            pending=False
        if w[0]<1 and start is not None and i-start>=2 and not bought and r.Index>=START:
            pred=scores.at[r.Index,"vs_index" if w[1]>0 else "vs_cash"]
            if policy=="timer" or (policy=="forest" and pred>.0038) or (policy=="lag2" and pending):
                bought=True
            pending=pd.notna(pred) and pred>.0038
        target=((1+w[0])/2,w[1]/2) if bought else w
        if target!=prev_target:
            assert i>0
            weights[r.Index]=(rows.index[i-1],target)
        last=w
        prev_target=target
    return weights


def evaluate(base,pred):
    sys.path.insert(0,str(HERE.parent/"u75"))
    from conti import CASES,simulate
    from studio import stats
    reference=pd.read_csv(OUT/"BASE_U75.csv.gz",parse_dates=["date"]).set_index(["market","bps","date"]).sort_index().nav
    all_stats=[];daily=[]; orders=[]; counts=[]
    for (m,bps),g in base.groupby(["market","bps"]):
        g=g.set_index("date")
        case=next(c for c in CASES if c.fee==bps and c.delay==0)
        scores=pred[pred.market==m].set_index("date").reindex(g.index)
        for policy in ["base","forest","timer","lag2"]:
            rules=schedule(g,scores,policy)
            book=simulate(g.core,g.benchmark,rules,case)
            if policy=="base":
                np.testing.assert_allclose(book.nav,reference.loc[m,bps],rtol=1e-10)
            short=g.loc[:"2023-06-15"]
            prior=schedule(short,scores.reindex(short.index),policy)
            np.testing.assert_allclose(simulate(short.core,short.benchmark,prior,case).nav,
                                       book.loc[short.index,"nav"],rtol=1e-11)
            days=book.index[book.target.eq(.75)]
            tagged=dict(market=m,bps=bps,policy=policy)
            protected=g.risk_weight.lt(1)
            distinct=g[["risk_weight","index_weight"]].ne(g[["risk_weight","index_weight"]].shift()).any(axis=1).cumsum()
            allowed=pd.Series(np.arange(len(g)),index=g.index).groupby(distinct).cumcount().ge(2)
            actionable=protected & allowed & (g.index>=START)
            counts.append(dict(**tagged,eligible_regimes=distinct[actionable].nunique(),eligible_sessions=int(actionable.sum()),
                               eligible_with_forecast=int((actionable & np.where(g.index_weight>0,scores.vs_index.notna(),scores.vs_cash.notna())).sum()),
                               early_reentries=len(days)))
            daily.append(book.nav.rename("nav").to_frame().assign(**tagged).reset_index())
            trades=book.loc[book.target.notna(),["target","target_benchmark","fee","turn_u44","turn_benchmark"]]
            orders.append(trades.assign(**tagged).reset_index())
            for window,start in [("intero","2020"),("attivo","2022"),("2024+","2024"),("lug26+","2026-07-01")]:
                all_stats.append(dict(**tagged,window=window,**stats(book.loc[start:,"nav"])))
    for rows,name in [(pd.concat(daily),"RIENTRO_NAV.csv.gz"),(pd.concat(orders),"RIENTRO_ORDINI.csv"),
                      (pd.DataFrame(all_stats),"RIENTRO_SINTESI.csv"),(pd.DataFrame(counts),"RIENTRO_OCCASIONI.csv")]:
        rows.to_csv(OUT/name,index=False,float_format="%.12g",compression=COMPRESS if name.endswith(".gz") else None)
    all_nav=pd.concat(daily)
    mono=all_nav.query("bps==15").set_index("date").groupby(["market","policy"])
    changes=[]
    for (m,p),one in mono:
        x=one.loc["2022":,"nav"]
        for d,r in np.log(x.groupby(x.index.to_period("M")).first()).diff().dropna().items():
            changes.append((d,m,p,r))
    matrix=pd.DataFrame(changes,columns=["period","market","policy","r"]).pivot(index="period",columns=["market","policy"],values="r")
    rng=np.random.default_rng(8612);n=len(matrix);assert n==58 and matrix.notna().all().all()
    draw=((rng.integers(0,n,(10000,10))[:,:,None]+np.arange(6))%n).reshape(10000,-1)[:,:n]
    cis=[]
    for m in ["USA","EU","TR"]:
        for ref in ["base","timer"]:
            a=matrix[m,"forest"].to_numpy()
            b=matrix[m,ref].to_numpy()
            draws=np.expm1(a[draw].mean(axis=1)*12)-np.expm1(b[draw].mean(axis=1)*12)
            cis.append((m,ref,np.expm1(a.mean()*12)-np.expm1(b.mean()*12),*np.quantile(draws,[.025,.975])))
    pd.DataFrame(cis,columns=["market","ref","delta","low95","high95"]).to_csv(OUT/"RIENTRO_INTERVALLO.csv",index=False,float_format="%.12g")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("step",choices=["score","backtest"])
    parser.add_argument("--cache",type=Path,default=Path("work84"))
    args=parser.parse_args()
    base=pd.read_csv(OUT/"BASE_RISERVA.csv.gz",parse_dates=["date"])
    filename=OUT/"RIENTRO_PREVISIONI.csv.gz"
    if args.step=="score":
        full,fits=estimates(base,args.cache)
        small,_=estimates(base,args.cache,"2023-06-15")
        ids=["market","date"]; cols=["vs_cash","vs_index"]
        np.testing.assert_allclose(full.set_index(ids).loc[small.set_index(ids).index,cols],
                                   small.set_index(ids)[cols],equal_nan=True,atol=1e-13)
        full.to_csv(filename,index=False,float_format="%.15g",compression=COMPRESS)
        pd.DataFrame(fits,columns=["refit","latest_maturity","n_train","n_predictions"]).to_csv(OUT/"RIENTRO_FIT.csv",index=False)
    else:
        evaluate(base,pd.read_csv(filename,parse_dates=["date"]))
