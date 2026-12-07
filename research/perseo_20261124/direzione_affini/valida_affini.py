"""Verifica appaiata prima per piano e poi per calendario comune ai tre panieri."""
import numpy as np
import pandas as pd
from affini import INPUT,OUT,KEY,PEER,load_csv,save
from stima_affini import RULES
from valuta_barre import MARKETS,VARIANTS,periods,joint
from episodi import rotations

METHODS = [*RULES,"PLACEBO"]


def concordance(g,rule):
    """Probabilità pesata che un vincitore batta un perdente nello stesso decile di e."""
    correct, total = 0., 0.
    for _,s in g.groupby("risk_decile"):
        hi, lo = s[s.upper>0], s[s.lower>0]
        if hi.empty or lo.empty:
            continue
        w = hi.upper.to_numpy()[:,None]*lo.lower.to_numpy()[None,:]
        w *= hi.ticker.to_numpy()[:,None]!=lo.ticker.to_numpy()[None,:]
        delta = hi[rule].to_numpy()[:,None]-lo[rule].to_numpy()[None,:]
        correct += (w*((delta>0)+.5*(delta==0))).sum()
        total += w.sum()
    return (correct/total if total else np.nan),total


def old_groups():
    groups = {}
    primary = load_csv(INPUT/"metriche_per_piano.csv")
    pm = load_csv(INPUT/"mensili.csv").query("bps==15 and lag==0")
    signs = load_csv(INPUT/"piani_segno.csv")
    for m in MARKETS:
        s = primary[primary.market.eq(m)]
        v = pm[pm.market.eq(m)].set_index("date")
        for rule in VARIANTS:
            for metric in ("brier","ic"):
                w = s.pivot(index="date",columns="method",values=metric)
                groups[metric,m,rule,"BASE"] = (w[rule]-w.BASE).dropna()
            for ref in ("U109","BASE"):
                groups["log_mensile",m,rule,ref] = v[rule]-v[ref]
        s = signs[signs.market.eq(m)]
        for metric in ("sign","upper"):
            w = s.pivot(index="date",columns="method",values=metric)
            groups["segno_"+metric,m,"QNUOVE","QBASE"] = w.QNUOVE-w.QBASE
        nav = load_csv(INPUT/f"nav_segno_{m}.csv.gz").query("bps==15 and lag==0")
        curves = nav.pivot(index="date",columns="method",values="nav").loc[rotations("selezione_regionale.csv",m).index]
        gains = np.log(curves.shift(-1)/curves).iloc[:-1]
        for ref in ("U109","QBASE"):
            groups["log_mensile",m,"QNUOVE",ref] = gains.QNUOVE-gains[ref]
    return groups


def prediction_metrics():
    data = load_csv(OUT/"previsioni_full.csv.gz")
    info = load_csv(OUT/"variabili_full.csv.gz")
    fields = ["n_peers",*[x+"_raw" for x in PEER]]
    data = data.merge(info[KEY+fields],on=KEY,validate="one_to_one")
    metrics,pairs,coverage = [],[],[]
    for (m,date),g in data.groupby(["market","date"]):
        observable = g[g.upper.notna()&g.lower.notna()]
        exposed = g[g.risk_decile>=9]
        high = observable[observable.risk_decile>=9]
        coverage.append(dict(market=m,date=date,universe=len(g),observed=len(observable),high=len(exposed),high_observed=len(high),
                             high_extreme=(high.upper+high.lower).sum(),at_least3=(g.n_peers>=3).sum(),
                             both=g[[x+"_raw" for x in PEER]].notna().all(axis=1).sum(),
                             both_high=exposed[[x+"_raw" for x in PEER]].notna().all(axis=1).sum()))
        if observable.empty:
            continue
        two = g.sort_values(["e","ticker"],ascending=[False,True]).head(2)
        assert len(two)==2
        for rule in METHODS:
            mass = high.upper+high.lower
            sign = ((high.upper*(1-high[rule])**2+high.lower*high[rule]**2).sum()/mass.sum()
                    if mass.sum()>0 else np.nan)
            auc,npairs = concordance(high,rule)
            row = dict(market=m,date=date,method=rule,sign=sign,concordanza=auc,pair_mass=npairs,
                       upper=((observable.upper-observable.e*observable[rule])**2).mean())
            metrics.append(row)
            if rule=="PLACEBO":
                continue
            pick = two.sort_values([rule,"ticker"],ascending=[False,True])
            a,b = list(pick.itertuples())
            success = np.nan
            if np.isfinite(a.forward_return+b.forward_return):
                success = float(a.forward_return>b.forward_return)+.5*float(a.forward_return==b.forward_return)
            pairs.append(dict(market=m,date=date,method=rule,scelto=a.ticker,altro=b.ticker,rischio_scelto=a.e,rischio_altro=b.e,
                              q_scelto=getattr(a,rule),q_altro=getattr(b,rule),vantaggio=a.forward_return-b.forward_return,successo=success))
    return pd.DataFrame(metrics),pd.DataFrame(pairs),pd.DataFrame(coverage)


def run():
    groups = old_groups()
    metrics,pairs,coverage = prediction_metrics()
    summary,scenarios,choices,monthly,annual = [],[],[],[],[]
    for m in MARKETS:
        s = metrics[metrics.market.eq(m)]
        for metric in ["sign","concordanza","upper"]:
            w = s.pivot(index="date",columns="method",values=metric).dropna()
            for ref in (["LOCALE","PLACEBO"] if metric=="sign" else ["LOCALE"]):
                groups["affini_"+metric,m,"AFFINI",ref] = w.AFFINI-w[ref]
            for label,t in periods(w.rename_axis("date").reset_index()):
                summary.append(dict(market=m,phase=label,metric=metric,n=len(t),LOCALE=t.LOCALE.mean(),AFFINI=t.AFFINI.mean(),
                                    PLACEBO=t.PLACEBO.mean(),gain=(t.AFFINI.mean()-t.LOCALE.mean() if metric=="concordanza"
                                               else 1-t.AFFINI.mean()/t.LOCALE.mean())))
            for year,t in w.groupby(w.index.year):
                annual.append(dict(market=m,year=year,metric=metric,n=len(t),LOCALE=t.LOCALE.mean(),AFFINI=t.AFFINI.mean()))
        d = load_csv(OUT/f"segnali_affini_{m}.csv")
        active = d[d.available & d.proposta.ne(d.old)]
        changed = active.LOCALE.ne(active.AFFINI)
        choices.append(dict(market=m,proposte=len(active),accettate_locale=active.LOCALE.ne(active.old).sum(),
                            accettate_affini=active.AFFINI.ne(active.old).sum(),cambiate=changed.sum(),
                            entrambi_quinto_alto=((active.c_risk_decile>=9)&(active.t_risk_decile>=9)).sum()))
        nav = load_csv(OUT/f"nav_affini_{m}.csv.gz")
        clock = rotations("selezione_regionale.csv",m).index
        for (fee,lag),g in nav.groupby(["bps","lag"]):
            curves = g.pivot(index="date",columns="method",values="nav")
            cc = curves.loc[clock]
            assert len(cc)==83 and cc.notna().all().all()
            r = np.log(cc.shift(-1)/cc).iloc[:-1]
            if (fee,lag)==(15,0):
                for ref in ["LOCALE","U109"]:
                    groups["log_mensile",m,"AFFINI",ref] = r.AFFINI-r[ref]
            r["end"] = clock[1:]
            r = r.rename_axis("date").reset_index()
            monthly.append(r.assign(market=m,bps=fee,lag=lag))
            for phase,t in periods(r):
                years = (t.end-t.date).dt.days.sum()/365.2425
                ann = np.expm1(t[cc.columns].sum()/years)
                row = dict(market=m,bps=fee,lag=lag,phase=phase,n=len(t),**ann.to_dict())
                if phase=="intero":
                    row.update({"dd_"+k:(curves[k]/curves[k].cummax()-1).min() for k in cc.columns})
                scenarios.append(row)
    ci = joint(groups,78)
    old = load_csv(INPUT/"intervalli_60.csv")
    ids = ["tipo","market","method","base"]
    previous = ci.merge(old,on=ids,validate="one_to_one")
    assert len(previous)==60
    np.testing.assert_allclose(previous.delta_x,previous.delta_y,atol=2e-14)
    summary,scenarios = pd.DataFrame(summary),pd.DataFrame(scenarios)
    decisions = []
    for m in MARKETS:
        scores = summary[(summary.market==m)&(summary.metric=="sign")].set_index("phase")
        bounds = ci[(ci.market==m)&(ci.method=="AFFINI")].set_index(["tipo","base"])
        econ = scenarios[scenarios.market==m].set_index(["bps","lag","phase"])
        whole = econ.loc[15,0,"intero"]
        predictive = (scores.loc["intero","gain"]>=.02 and scores.loc[["dal2024","senza2025"],"gain"].gt(0).all()
                      and all(bounds.loc[("affini_sign",ref),"high"]<0 for ref in ["LOCALE","PLACEBO"])
                      and bounds.loc[("affini_concordanza","LOCALE"),"low"]>0)
        economic = (whole.AFFINI-whole.U109>=.02 and whole.dd_AFFINI-whole.dd_U109>=-.02
                    and all(bounds.loc[("log_mensile",ref),"low"]>0 for ref in ["LOCALE","U109"])
                    and all(econ.loc[k,"AFFINI"]>econ.loc[k,"U109"] for k in
                            [(30,0,"intero"),(15,1,"intero"),(15,0,"dal2024"),(15,0,"senza2025")]))
        decisions.append(dict(market=m,predittivo=predictive,economico=economic,adozione=predictive and economic))
    for name, d in [("metriche_per_piano",metrics),("duelli",pairs),("copertura",coverage),("metriche",summary),("annuali",pd.DataFrame(annual)),
                    ("scenari",scenarios),("cambi",pd.DataFrame(choices)),("mensili",pd.concat(monthly)),
                    ("intervalli_78",ci),("criteri",pd.DataFrame(decisions))]:
        save(d,OUT/(name+".csv"))


if __name__=="__main__":
    run()
