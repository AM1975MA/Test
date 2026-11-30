"""Confronti lordi a pesi uguali. Eseguire dalla directory di lavoro prezzi di U62."""
import argparse
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd
from scipy.stats import rankdata

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT/"u60"))
from ranking60 import prices

MARKETS=("USA","EU","TR")


def signal(close, opening):
    points=[]
    for h in (0,21,42):
        last=opening-1-h
        assert last>=2
        a=close[last-2:last+1]
        price=np.full(a.shape[1],np.nan)
        for day in a:
            ok=np.isfinite(day)&(day>0)
            price[ok]=day[ok]
        points.append(price)
    latest,previous,first=np.log(np.asarray(points))
    recent=latest-previous
    old=previous-first
    return dict(recent=recent,old=old,acc=recent-old,mom=recent+old)


def mean(a):
    return float(np.mean(a)) if len(a) and np.isfinite(a).all() else np.nan


def portfolio(op,i,j,idx):
    if not len(idx):
        return np.nan
    return mean(op[j,idx]/op[i,idx])


def blend(top,score):
    f=score[top]
    if not np.isfinite(f).all():
        return top[:2]
    # Multiplication by a common denominator avoids floating-point tie-break errors.
    value=3*np.arange(len(top),0,-1)+rankdata(f)
    return top[np.argsort(-value,kind="stable")[:2]]


def partial_ic(acc,mom,ret):
    good=np.isfinite(acc)&np.isfinite(mom)&np.isfinite(ret)
    if good.sum()<6:
        return np.nan
    controls=np.column_stack([np.ones(good.sum()),rankdata(np.arange(len(acc))[good]),rankdata(mom[good])])
    a,b=rankdata(acc[good]),rankdata(ret[good])
    ar=a-controls@np.linalg.lstsq(controls,a,rcond=None)[0]
    br=b-controls@np.linalg.lstsq(controls,b,rcond=None)[0]
    if min(np.linalg.norm(ar),np.linalg.norm(br))<1e-8:
        return np.nan
    return np.corrcoef(ar,br)[0,1]


def direction(diff):
    return bool(np.isfinite(diff) and diff>1e-12)


def evaluate(market, dates, names, op, close, top10, recorded):
    out=[]; ranks=[]; detail=[]
    ids=pd.Index(names)
    for date,block in top10.groupby("date"):
        rec=recorded.loc[(market,date)]
        target=rec.target.split("|") if pd.notna(rec.target) else []
        t=ids.get_indexer(target)
        ranked=block.sort_values("rank")
        assert ranked.known.max()<date and ranked.end.nunique()==1
        ten=ids.get_indexer(ranked.ticker)
        assert np.all(ten>=0) and np.all(t>=0)
        n=ten[:2]
        assert list(names[n])==rec.native.split("|")
        diff=bool(target and set(t)!=set(n))
        meta=dict(market=market,date=date,end=ranked.end.iloc[0],period=rec.period)
        i,j=dates.get_indexer([date,meta["end"]])
        assert i>=45 and j>i+6
        signals=[signal(close,k) for k in (i,i+5)]
        for k,sc in zip((i,i+5),signals):
            alt=signal(close[:k],k)
            for key in sc:
                np.testing.assert_array_equal(sc[key],alt[key])
        picks={h:blend(ten,signals[0][h]) for h in ("acc","mom")}
        for lag in (0,1):
            entry=i+lag; exit_=j+lag
            realized=np.log(op[exit_,ten]/op[entry,ten])
            rr=dict(meta,lag=lag,ten_signal=np.isfinite(signals[0]["acc"][ten]).all(),
                    partial_ic=partial_ic(signals[0]["acc"][ten],signals[0]["mom"][ten],realized))
            for method,chosen in dict(native=n,**picks).items():
                a,b=op[exit_,chosen]/op[entry,chosen]
                rr.update({method+"_names":"|".join(names[chosen]),method+"_A":np.log(a),method+"_B":np.log(b),
                           method+"_pair":np.log(mean([a,b])),method+"_changed":set(chosen)!=set(n)})
            ranks.append(rr)
            for w,sc in zip((0,5),signals):
                at=i+w+lag
                base=portfolio(op,entry,exit_,t)
                pre=1. if w==0 and len(t) else portfolio(op,entry,at,t)
                # If held prices are missing at the rebalance, no invented fill.
                loc=portfolio(op,at,exit_,n)
                available=np.isfinite(op[at,np.union1d(t,n)]).all() if len(t) else False
                alt=pre*loc if available else np.nan
                if not diff and target:
                    # Identical basket is held throughout, so there is no mid-cycle rebalancing.
                    alt=base
                row=dict(meta,lag=lag,check=w,known=dates[i+w-1],execution=dates[at],target="|".join(target),
                         native=rec.native,members=len(t),diff=diff,fill_possible=available,
                         target_gross=base-1,native_switch_gross=alt-1,plan_before=pre-1,
                         native_before=portfolio(op,entry,at,n)-1,plan_after=base/pre-1,
                         native_after=loc-1,always_local_edge=np.log(alt/base))
                for f in ("recent","old","acc","mom"):
                    row[f+"_plan"]=mean(sc[f][t])
                    row[f+"_native"]=mean(sc[f][n])
                for method in ("acc","mom"):
                    adopt=bool(diff and direction(row[method+"_native"]-row[method+"_plan"]))
                    # When a switch was signalled but the open is missing, record its missing paired outcome.
                    wealth=alt if adopt else base
                    row.update({method+"_switch":adopt,method+"_gross":wealth-1,
                                method+"_edge":np.log(wealth/base)})
                if w==0 and not lag and market in ("TR","EU") and rec.period=="ESTENSIONE":
                    control=pd.read_csv(ROOT/"u62/results/ATTRIBUZIONE_REPLICA.csv")
                    q=control[(control.market==market)&(control.date==date.strftime("%Y-%m-%d"))].iloc[0]
                    np.testing.assert_allclose([np.log(base),np.log(alt)],[q.target_log,q.native_log],atol=1e-9)
                out.append(row)
                if rec.period=="ESTENSIONE" and market=="TR" and lag==0:
                    for tick in np.union1d(t,n):
                        detail.append(dict(meta,check=w,ticker=names[tick],known=dates[i+w-1],in_plan=tick in t,
                                           in_native=tick in n,recent=sc["recent"][tick],old=sc["old"][tick],
                                           acc=sc["acc"][tick],mom=sc["mom"][tick],
                                           outcome=op[exit_,tick]/op[at,tick]-1))
    return out,ranks,detail


def stats(v, historical):
    x=v.to_numpy(); clean=x[np.isfinite(x)]
    result=dict(n=len(clean),mean=np.nan,positive=0,negative=0,omit_best3=np.nan,lo=np.nan,hi=np.nan)
    if not len(clean):
        return result
    result.update(mean=clean.mean(),positive=int((clean>1e-12).sum()),negative=int((clean< -1e-12).sum()))
    if historical:
        rng=np.random.default_rng(6321)
        n=len(x); starts=rng.integers(0,n,(5000,(n+5)//6))
        indices=((starts[:,:,None]+np.arange(6))%n).reshape(5000,-1)[:,:n]
        s=x[indices]; counts=np.isfinite(s).sum(axis=1); good=counts>0
        result["lo"],result["hi"]=np.quantile(np.nansum(s[good],axis=1)/counts[good],[.025,.975])
        if len(clean)>3:
            result["omit_best3"]=np.sort(clean)[:-3].mean()
    return result


def summarize(actions,ranks):
    output=[]
    for (m,p,lag,w),g in actions.groupby(["market","period","lag","check"]):
        for method in ("acc","mom"):
            metric=g[method+"_edge"]
            changed=g[method+"_switch"]
            out=dict(market=m,period=p,lag=lag,test="PIANO" if w==0 else "QUINTA_CHIUSURA",method=method,
                     planned=changed.sum(),diff=g["diff"].sum(),signal_coverage=(g["diff"]&g[method+"_plan"].notna()&g[method+"_native"].notna()).sum(),
                     resolved=metric[changed].count(),wins=(metric[changed]>1e-12).sum(),
                     delta_when_switch=metric[changed].mean(),**stats(metric,p=="STORIA"))
            output.append(out)
        both=g.acc_edge-g.mom_edge
        output.append(dict(market=m,period=p,lag=lag,test="PIANO" if w==0 else "QUINTA_CHIUSURA",
                           method="acc_meno_mom",**stats(both,p=="STORIA")))
    for (m,p,lag),g in ranks.groupby(["market","period","lag"]):
        for field in ("A","B","pair"):
            for method,base in (("acc","native"),("mom","native"),("acc","mom")):
                delta=g[method+"_"+field]-g[base+"_"+field]
                output.append(dict(market=m,period=p,lag=lag,test="TOP10_"+field,method=method+"_meno_"+base,
                                   **stats(delta,p=="STORIA")))
        output.append(dict(market=m,period=p,lag=lag,test="IC_PARZIALE",method="acc",**stats(g.partial_ic,p=="STORIA")))
    return pd.DataFrame(output)


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--inputs",type=Path,required=True)
    parser.add_argument("--cache",type=Path,default=Path("cache_tr"))
    parser.add_argument("--out",type=Path,default=HERE/"results")
    args=parser.parse_args()
    args.out.mkdir(exist_ok=True,parents=True)
    table=pd.read_csv(ROOT/"u60/results/TOP10.csv",parse_dates=["date","end","known"])
    plans=pd.read_csv(ROOT/"u62/results/SCELTA_LOCALE_MESI.csv",parse_dates=["date"]).query("lag==0").set_index(["market","date"])
    actions=[];ranks=[];raw=[]
    for m in MARKETS:
        d,n,o,c=prices(m,args.inputs,args.cache)
        a,b,v=evaluate(m,d,n,o,c,table[table.market==m],plans)
        actions.extend(a);ranks.extend(b);raw.extend(v)
    actions=pd.DataFrame(actions);ranks=pd.DataFrame(ranks);raw=pd.DataFrame(raw)
    mapping=pd.read_csv("review_src/u19_raw/data/TR1846_CLASSIFICATION.csv").set_index("isin")
    raw["symbol"]=raw.ticker.map(mapping.symbol); raw["name"]=raw.ticker.map(mapping.name)
    # Replicate native model variables on the original U59 per-ISIN frames with their own sessions.
    fields=("acc_mom_5_21","acc_mom_21_63")
    with ZipFile(next(args.inputs.rglob("PERSEO_U19_DATI_COMPLETI.zip"))) as z:
        arch=pd.read_pickle(z.open("data/TR_COMPACT.pkl"))
        arch=arch[pd.to_datetime(arch.signal_date)==pd.Timestamp("2026-06-30")].set_index("ticker")
        manifest=json.loads(z.read("data/FEATURES.json"))
    assert all(f in manifest["RETURN"] for f in fields)
    for tick,g in raw.groupby("ticker"):
        frame=pd.read_pickle(args.cache/"frames"/(tick+".pkl")).Close
        for row in g.itertuples():
            past=frame.loc[:row.known]
            assert (row.known-past.index[-1]).days<=5
            values=past.iloc[-1]/past.iloc[[-6,-22,-64]].to_numpy()-1
            acc=[values[0]-5/21*values[1],values[1]-values[2]/3]
            raw.loc[row.Index,list(fields)]=acc
            if row.known==pd.Timestamp("2026-06-30"):
                np.testing.assert_allclose(acc,arch.loc[tick,list(fields)].astype(float),atol=1e-12)
    summary=summarize(actions,ranks)
    for name,data in (("CICLI",actions),("RANKING",ranks),("TR_TITOLI",raw),("SINTESI",summary)):
        data.to_csv(args.out/(name+".csv"),index=False,float_format="%.11g")


if __name__=="__main__":
    main()
