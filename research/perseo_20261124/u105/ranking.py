"""One causal additive correction to the archived U103 score, with a neutral missing value."""
import argparse
from collections import deque
from pathlib import Path
import warnings

import numpy as np
import pandas as pd

from tenuta import END, PREFIX, PROJECT, History, rank, strata_for, trajectory, winners
from riaddestra import Ridge, frame, local_data, selected, simulate, weekly
from gruppi import zscore
from confronta import metrics, paired_interval


def strength(data, retention):
    strata = strata_for(data)
    result = np.zeros(len(data))
    for group in np.unique(strata):
        mask = (strata == group) & np.isfinite(retention)
        if mask.sum() >= 3:
            result[mask] = zscore(rank(retention[mask]))
    return result


def forecast(m, cache, work, cut):
    work.mkdir(parents=True, exist_ok=True)
    hist = History(m, cache, cut)
    values = trajectory(hist)
    forecast_history = weekly(hist, m, work)
    roster = frame(m, cache, cut)
    main, improvement = Ridge(5), Ridge(1)
    pending = deque()
    rows = []
    for day, g in roster.groupby("date", sort=True):
        while pending and pending[0][0] < day:
            _, old, strength_old, prior_score, r, mature = pending.popleft()
            if np.isfinite(r).sum() < 8:
                continue
            labels = winners(r)
            weights = np.ones(len(r))
            main.add(old, labels, weights)
            if mature:
                improvement.add(strength_old[:, None], labels-prior_score, weights)
        t = hist.dates.get_loc(day)-1
        ids = hist.tickers.get_indexer(g.ticker)
        assert ids.min() >= 0 and (g.known==hist.dates[t]).all() and hist.dates[t] < day
        features, mom, _ = local_data(hist, t, ids, forecast_history[day][ids])
        x = features["neutra"]
        base = main.predict(x, np.mean(np.column_stack([rank(v) for v in mom.T]), axis=1))
        obs = values[t, ids]
        s = strength(x, obs)
        beta = max(0., improvement.predict(np.ones((1,1)), np.zeros(1))[0])
        score = base + beta*s
        assert np.array_equal(base[~np.isfinite(obs)], score[~np.isfinite(obs)])
        if day.year >= 2020:
            rows.append(pd.DataFrame(dict(origine=day, fine=g.end, ticker=g.ticker, esito=g.ret, U103=base,
                                          U105=score, tenuta=obs, forza=s, coefficiente=beta, mesi_fit=improvement.n)))
        if pd.notna(g.end.iloc[0]):
            pending.append((g.end.iloc[0], x, s, base, g.ret.to_numpy(), main.n>=12))
    return hist, pd.concat(rows, ignore_index=True)


def evaluate(scores):
    orders, months = [], []
    for day, g in scores.groupby("origine"):
        y = g.esito.to_numpy()
        hi, lo = (pd.Series(winners(r), index=g.index) for r in (y,-y))
        ref = selected(g, "U103").index
        for model in ["U103","U105"]:
            picks = selected(g, model)
            orders.append(picks[["origine","ticker"]].assign(modello=model,scelta="decile",peso=1/len(picks)))
            if pd.isna(g.fine.iloc[0]):
                continue
            add, remove = picks.index.difference(ref), ref.difference(picks.index)
            months.append(dict(origine=day, fine=g.fine.iloc[0], modello=model, selezionati=len(picks),
                               vincitori=hi.loc[picks.index].sum(), perdenti=lo.loc[picks.index].sum(),
                               quota=hi.loc[picks.index].sum()/hi.sum(), quota_bottom=lo.loc[picks.index].sum()/lo.sum(),
                               sostituzioni=len(add), top_entrati=hi.loc[add].sum(), top_usciti=hi.loc[remove].sum(),
                               bottom_entrati=lo.loc[add].sum(), bottom_usciti=lo.loc[remove].sum(),
                               beta=g.coefficiente.iloc[0]))
    return pd.concat(orders), pd.DataFrame(months)


def run(m, cache, work, out):
    dest = work/m
    hist, scores = forecast(m,cache,dest,END)
    archive = PROJECT/"u103/risultati"
    past = pd.concat([pd.read_csv(x,parse_dates=["origine","fine"]) for x in sorted(archive.glob(f"punteggi_{m}_*.csv.gz"))])
    keys = ["origine","ticker"]
    a, b = [df.sort_values(keys).reset_index(drop=True) for df in (scores,past)]
    pd.testing.assert_frame_equal(a[keys+["fine"]],b[keys+["fine"]])
    for c in ["esito","U103"]:
        np.testing.assert_allclose(a[c],b[c],rtol=2e-10,atol=1e-12,equal_nan=True)
    orders, monthly = evaluate(scores)
    picks = orders.loc[orders.modello.eq("U103"),keys].sort_values(keys).reset_index(drop=True)
    pd.testing.assert_frame_equal(picks,b.loc[b.scelto_U103.eq(1),keys].reset_index(drop=True))
    orders.to_csv(dest/"scelte.csv.gz",index=False,float_format="%.15g")
    with np.load(cache/(m+".npz")) as f:
        opening=f["open"][:len(hist.dates)]
    simulate(hist,opening,m,dest)
    op = pd.read_csv(dest/"aperture.csv.gz",parse_dates=["data"]).rename(columns={"data":"origine"})
    op["netto"] = op.groupby("modello").apertura.shift(-1)/op.apertura-1
    monthly = monthly.merge(op[["origine","modello","netto"]],on=["origine","modello"],validate="one_to_one")
    assert len(monthly)==164 and monthly.netto.notna().all()
    archived = pd.read_csv(PROJECT/f"u104/risultati/mesi_{m}.csv",parse_dates=["origine","fine"]).query('modello=="U103"')
    newbase = monthly.query('modello=="U103"').sort_values("origine")
    np.testing.assert_array_equal(newbase.origine, archived.origine)
    np.testing.assert_allclose(newbase[["quota","quota_bottom","netto"]],archived[["quota","quota_bottom","netto"]],atol=2e-12,rtol=2e-11)
    sub = dest/"taglio"
    sub.mkdir(exist_ok=True)
    with np.load(cache/(m+".npz")) as f:
        take = pd.DatetimeIndex(f["dates"])<=PREFIX
        np.savez_compressed(sub/(m+".npz"),**{k:f[k] if k=="names" else f[k][take] for k in f.files})
    _, short = forecast(m,sub,dest/"prefisso",PREFIX)
    cols = keys + ["U103","U105","tenuta","forza","coefficiente","mesi_fit"]
    pd.testing.assert_frame_equal(scores.loc[scores.origine<=PREFIX,cols].reset_index(drop=True),short[cols],check_exact=True)
    monthly.to_csv(out/f"mesi_{m}.csv",index=False,float_format="%.15g")
    changes = orders.pivot(index=keys,columns="modello",values="peso").dropna(how="all")
    changes = changes[changes.isna().any(axis=1)].reset_index().merge(scores[keys+["tenuta","esito"]],on=keys)
    changes.to_csv(out/f"sostituzioni_{m}.csv",index=False,float_format="%.12g")
    print(m,len(scores),"punteggi verificati,",len(short),"al taglio",flush=True)


def summarize(out):
    annual, exclusions, report = [], [], []
    for m in ["USA","EU","TR"]:
        monthly = pd.read_csv(out/f"mesi_{m}.csv",parse_dates=["origine","fine"])
        up = monthly.query('modello=="U105"').set_index(["origine","fine"]).sort_index()
        refs = pd.read_csv(PROJECT/f"u104/risultati/mesi_{m}.csv",parse_dates=["origine","fine"])
        for ref, g in refs.groupby("modello"):
            base = g.set_index(["origine","fine"]).sort_index()
            assert up.index.equals(base.index)
            pairs = pd.DataFrame(index=up.index)
            for col in ["quota","netto"]:
                pairs[col+"_U100"], pairs[col+"_U103"] = base[col], up[col]
            pairs["giorni"] = (pairs.index.get_level_values("fine")-pairs.index.get_level_values("origine")).days
            pairs["anno"] = pairs.index.get_level_values("origine").year
            def output(part, ci=False):
                row = metrics(part)
                if ci:
                    row.update(paired_interval(part))
                row = {k.replace("_U100","_base").replace("_U103","_U105"):v for k,v in row.items()}
                ix = part.index
                return dict(mercato=m,riferimento=ref,**row,
                            quota_bottom_base=base.loc[ix,"quota_bottom"].mean(),quota_bottom_U105=up.loc[ix,"quota_bottom"].mean(),
                            top_base=base.loc[ix,"top"].sum(),top_U105=up.loc[ix,"vincitori"].sum(),
                            bottom_base=base.loc[ix,"bottom"].sum(),bottom_U105=up.loc[ix,"perdenti"].sum())
            yr = []
            for year, part in pairs.groupby("anno"):
                yr.append(dict(anno=year,**output(part)))
                exclusions.append(dict(anno_escluso=year,**output(pairs[pairs.anno!=year])))
            annual.extend(yr)
            top_year = max(yr,key=lambda r:r["totale_netto_U105"])["anno"]
            for name,part in [("intero",pairs),("2020_2023",pairs[pairs.anno<=2023]),("2024_2026",pairs[pairs.anno>=2024]),("senza_miglior_anno",pairs[pairs.anno!=top_year])]:
                report.append(dict(prova=name,anno_escluso=top_year if name=="senza_miglior_anno" else "",**output(part,name=="intero")))
    for name, contents in [("sintesi",report),("annuali",annual),("esclusioni",exclusions)]:
        pd.DataFrame(contents).to_csv(out/f"{name}.csv", index=False, float_format="%.12g")


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("market",choices=["EU","USA","TR","sintesi"])
    for f in ["cache","work","out"]:
        p.add_argument(f,type=Path)
    a=p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore",RuntimeWarning)
        if a.market=="sintesi":
            summarize(a.out)
        else:
            run(a.market,a.cache,a.work,a.out)
