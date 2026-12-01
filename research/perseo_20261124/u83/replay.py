"""Research runner. Invoke from the restored U76 working directory."""
import argparse
from pathlib import Path
import sys

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "u81"))
from segnali import END, parent_scores
import engine
import selection
import run76
from verify76 import rebuild_account, load_candidates, verify_buys

MODES = ("SCALA", "SEDUTA", "NOTTE", "TOTALE")
from estensioni import MACRO, WEIGHTS, ladder, history_weight
SPLITS = ("CONSENSO","DISACCORDO","TOTALE_INV")
SLOTS=("PRIMO","SECONDO","TOTALE55","TOTALE60")
CUT = pd.Timestamp("2023-06-15")


def portabile(plan, market, hist, usa, us_score, log):
    reasons = plan["reason"].copy()
    if market == "USA" or reasons == ["proxy", "proxy"]:
        return plan
    table = plan["table"].copy()
    original = list(plan["pair"])
    pair = original.copy()
    sources = list(plan["src"])
    used = {name for name, why in zip(pair, reasons) if why == "proxy"}
    ranked = us_score.where(usa.iloc[-1].reindex(us_score.index).gt(0)).dropna()
    ranks = ranked.rank(ascending=False, method="min")
    pool = ranked[(ranks >= 3) & (ranks <= 10) & ~ranked.duplicated(keep=False)].sort_values(ascending=False)
    open_slots = [j for j in (0,1) if reasons[j] != "proxy"]
    for source in pool.index:
        if not open_slots:
            break
        matches, metrics = selection.tracking(hist, usa, market, plan["day"], (source,), table.eligible)
        name = matches[0]
        if name is None or name in used:
            continue
        slot = open_slots.pop(0)
        pair[slot], sources[slot], reasons[slot] = name, source, "proxy"
        used.add(name)
        for field in ("err", "weeks", "proxycorr"):
            table[f"{field}{slot}"] = metrics[f"{field}0"]
        log.append(dict(day=plan["day"], slot=slot, parent=original[slot], chosen=name,
                        source=source, source_rank=int(ranks[source]), error=table.at[name,f"err{slot}"],
                        correlation=table.at[name,f"proxycorr{slot}"], known=plan["known"]))
    if tuple(pair) == plan["pair"] and reasons == plan["reason"]:
        return plan
    for j in open_slots:
        if pair[j] in used:
            pair[j] = selection.unique_best(table.score.where(table.eligible).drop(list(used), errors="ignore"))
    reserve, info = selection.opportunity(hist, table, pair)
    for field in ("corr0","corr1","n0","n1","reserve_eligible"):
        table = table.drop(columns=field, errors="ignore")
    table = table.join(info.drop(columns=["score","eligible","trend"]))
    return dict(plan, pair=tuple(pair), src=tuple(sources), reason=reasons, table=table,
                base_reserve=reserve, both_failed=all(reason!="proxy" for reason in reasons))


def session_stats(first, second, before, bars):
    cols = [first, second]
    with np.errstate(divide="ignore", invalid="ignore"):
        gaps = np.log(bars["O"][cols] / bars["C"][cols].shift())
        days = np.log(bars["C"][cols] / bars["O"][cols])
    gaps = gaps.loc[gaps.index < before].tail(63).replace([np.inf,-np.inf],np.nan)
    days = days.reindex(gaps.index).replace([np.inf,-np.inf],np.nan)
    valid = (gaps.notna() & days.notna()).all(axis=1)
    if valid.sum() < 50:
        return int(valid.sum()), {m:0. for m in MODES[1:]}
    def edge(data):
        scores = data.loc[valid].clip(-.10,.10).sum()
        return scores.iloc[0] - scores.iloc[1]
    d, g = edge(days), edge(gaps)
    return int(valid.sum()), dict(SEDUTA=d, NOTTE=g, TOTALE=d+g)


def run(parent, market, mode, until, out):
    folder = out/parent/mode/market
    folder.mkdir(exist_ok=True, parents=True)
    original_decision = selection.decide
    original_signal = engine.same_engine
    records, transfers, plans = [], [], {}
    cache = Path("work76")
    with np.load(cache/f"{market}_quotes.npz") as z:
        dt = pd.DatetimeIndex(z["dates"])
        bars = {k: pd.DataFrame(z[k][dt<=until], index=dt[dt<=until], columns=z["names"]) for k in ("O","C")}
    def decide(day, market, close, us_close, local_scores, us_scores, allowed):
        plan = original_decision(day, market, close, us_close, local_scores, us_scores, allowed)
        if mode == "SCALA":
            plan = portabile(plan, market, close.loc[close.index<day], us_close.loc[us_close.index<day],
                             selection.latest(us_scores,day)[1], transfers)
        plans[day] = plan
        return plan

    def signal(previous, stage, q, market, target):
        dates = pd.DatetimeIndex(q["dates"])
        rotations = np.flatnonzero(q["events"])
        adjusted = target.copy()
        matured = []
        for i,k in enumerate(rotations):
            day = dates[k]
            a,b = plans[day]["pair"]
            edge = dict.fromkeys(MODES[1:],0.)
            n = 0
            if a and b and a != b:
                n, edge = session_stats(a,b,day,bars)
            if i>=2:
                old=records[i-2]
                maturity=dates[rotations[i-1]]
                assert old["day"]<maturity<day
                if old["SEDUTA"] and old["a"] and old["b"]:
                    px=bars["O"].loc[[old["day"],maturity],[old["a"],old["b"]]]
                    if (px>0).all().all():
                        spread=np.log(px.iloc[1]/px.iloc[0])
                        value=np.sign(old["SEDUTA"])*(spread.iloc[0]-spread.iloc[1])
                        matured.append(np.clip(value,-.2,.2))
            hn,avg,se=0,np.nan,np.nan
            if mode in WEIGHTS:
                weight,hn,avg,se=history_weight(mode,edge["SEDUTA"],matured)
            elif mode in SLOTS:
                if mode in ("PRIMO","SECONDO"):
                    weight=.5+(1 if mode=="PRIMO" else -1)*int(n>=50)/6
                else:
                    weight=.5+np.sign(edge["TOTALE"])*(.05 if mode=="TOTALE55" else .10)
            elif mode in SPLITS:
                agreement=np.sign(edge["SEDUTA"])*np.sign(edge["NOTTE"])
                use=(mode=="TOTALE_INV" or (mode=="CONSENSO" and agreement>0)
                     or (mode=="DISACCORDO" and agreement<0))
                sign=-1. if mode=="TOTALE_INV" else 1.
                weight=.5+sign*int(use)*np.sign(edge["TOTALE"])/6
            elif mode in MODES[1:]:
                weight=0.5+np.sign(edge[mode])/6
            else:
                weight=.5
            records.append(dict(day=day,known=plans[day]["known"],a=a,b=b,n=n,weight_a=weight,history_n=hn,history_mean=avg,history_se=se,**edge))
            if weight != .5:
                left,right = [pd.Index(q["tickers"]).get_loc(t) for t in (a,b)]
                stop = rotations[i+1] if i+1 < len(rotations) else len(dates)
                rows = slice(k,stop)
                amount = target[rows,left] + target[rows,right]
                adjusted[rows,left] = amount * weight
                adjusted[rows,right] = amount * (1-weight)
                q["weights"][0,rows] = weight
                q["basew"][0,rows] = weight
        np.testing.assert_allclose(adjusted.sum(axis=1), target.sum(axis=1))
        return original_signal(previous,stage,q,market,adjusted)

    engine.scores = lambda source: parent_scores(source,parent,until)
    engine.decide,engine.same_engine = decide,signal
    if mode in MACRO:
        native=engine.gross_ladder
        def macro_source(close,us,market):
            original=native(close,us,market)
            control=ladder(close,us,market,False,False)
            np.testing.assert_array_equal(original,control.to_numpy())
            result=ladder(close,us,market,mode!="OROLOGIO",mode!="COPERTURA")
            if mode!="OROLOGIO":
                blanks=pd.DataFrame(np.nan,index=close.index,columns=["missing_"+str(i) for i in range(250)])
                wide=pd.concat([close,blanks],axis=1)
                invariant=ladder(wide,us,market,True,mode!="COPERTURA")
                np.testing.assert_array_equal(result,invariant)
                placebo=ladder(wide,us,market,False,False)
            else:
                placebo=control
            comparable=(close.notna()&close.shift(63).notna()).sum(axis=1).shift()
            pd.DataFrame(dict(native=original,applied=result,placebo=placebo,available63=comparable,
                              columns=len(close.columns))).rename_axis("day").to_csv(folder/"RISCHIO.csv")
            return result.to_numpy()
        engine.gross_ladder=macro_source
    run76.main(market,cache,folder.parent,until)
    pd.DataFrame(records).to_csv(folder/"SEGNALI.csv",index=False)
    pd.DataFrame(transfers,columns=["day","slot","parent","chosen","source","source_rank","error","correlation","known"]).to_csv(folder/"TRASFERIMENTI.csv",index=False)
    checks=[]
    candidates=load_candidates(folder)
    for fee in (15,30):
        buys=verify_buys(folder,fee,candidates)
        checks.append(dict(bps=fee,buys=len(buys),max_nav_error=rebuild_account(folder,market,fee,cache)))
    pd.DataFrame(checks).to_csv(folder/"CHECK.csv",index=False)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("parent",choices=("U76","U78"));p.add_argument("market",choices=("USA","EU","TR"))
    p.add_argument("mode",choices=(*MODES,*MACRO,*WEIGHTS,*SPLITS,*SLOTS));p.add_argument("out",type=Path)
    p.add_argument("--cut",action="store_true")
    args=p.parse_args()
    run(args.parent,args.market,args.mode,CUT if args.cut else END,args.out)
