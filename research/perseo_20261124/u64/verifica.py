"""Verifica indipendente dell'identità, della cronologia e delle previsioni di U64."""
import argparse
import gzip
import hashlib
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata, spearmanr
from sklearn.linear_model import Ridge

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
JULY = pd.Timestamp("2026-07-01")


def isin_valid(isin):
    digits = "".join(str(int(char, 36)) for char in isin)
    doubled = [int(x) * (1 + (i % 2)) for i, x in enumerate(reversed(digits))]
    return sum(sum(divmod(x, 10)) for x in doubled) % 10 == 0


def file_hash(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def source_manifest(work, inputs, registry):
    raw = (work / "tr_it.txt").read_text()
    section = raw[re.search(r"TRADING UNIVERSE\s*-\s*ETF\s*\n", raw).end():]
    official = re.findall(r"^\s*([A-Z]{2}[A-Z0-9]{9}\d)\s+\S", section, re.M)
    assert set(official) == set(registry.index)
    assert all(map(isin_valid, official))
    old = set(pd.read_csv(work / "review_src/u19_raw/data/TR1846_CLASSIFICATION.csv")["isin"])
    snapshots = {path.name: file_hash(path) for path in [
        work / "TR_IT_source.pdf", work / "etfdb_basic.csv", next(inputs.rglob("OLC108*.zip")),
        work / "review_src/u19_raw/data/TR1846_CLASSIFICATION.csv"]}
    series = []
    for path in sorted((work / "u64_cache/charts").glob("*.json.gz")):
        data = json.loads(gzip.decompress(path.read_bytes()))
        values = data.get("series", [])
        digest = hashlib.sha256(json.dumps(data, sort_keys=True, separators=(",",":")).encode()).hexdigest()
        series.append(dict(isin=path.name[:12], n=len(values), start=values[0][0] if values else "",
                           end=values[-1][0] if values else "", error=data.get("error",""), sha256=digest))
    manifest = pd.DataFrame(series)
    controls = set(pd.read_csv(RESULTS / "CONFRONTO_FONTI.csv")["isin"])
    expected = set(registry.index[~registry.xetra_vetted]) | controls
    assert expected == set(manifest["isin"])
    manifest.to_csv(RESULTS / "FONTI_CURVE.csv", index=False)
    return dict(broker_rows=len(official), broker_unique=len(set(official)), valid_isin=len(set(official)),
                legacy_still_listed=len(old & set(official)), legacy_absent=sorted(old-set(official)),
                source_hashes=snapshots, curve_attempts=len(manifest), curve_nonempty=int(manifest.n.gt(0).sum()))


def audit_panel(directory, registry):
    with np.load(directory / "PANNELLO_MENSILE.npz") as panel:
        families, names = panel["families"], panel["isin"]
        rep, x, y = panel["representative"], panel["x"].astype(float), panel["y"][:,:,0]
        dates, knowledge, ends = [pd.DatetimeIndex(panel[k]) for k in ("dates","known","end")]
        features = list(panel["features"])
    assert len(set(families)) == len(families)
    assert len(set(names)) == len(names)
    assert registry.loc[names,"status"].eq("AMMISSIBILE").all()
    if directory.name == "TR1846_LOCALE":
        assert registry.loc[names,"nel_vecchio_TR1846"].all()
    fits = pd.read_csv(directory / "FIT.csv", parse_dates=["date","known","last_train_end"])
    picks = pd.read_csv(directory / "SCELTE.csv", parse_dates=["date"])
    chosen = picks.set_index(["date","model","lag"])
    counts = []
    for i, row in enumerate(rep):
        valid = row >= 0
        ids = names[row[valid]]
        np.testing.assert_array_equal(registry.loc[ids, "family"].to_numpy(), families[valid])
        assert len(set(ids)) == int(valid.sum())
        assert np.isfinite(x[i,valid]).all() and np.isnan(x[i,~valid]).all()
        counts.append(valid.sum())
    observed = ((rep >= 0) & np.isfinite(y))
    cols = np.flatnonzero((rep>=0).any(axis=0))
    family_table = registry[registry.status.eq("AMMISSIBILE")]
    if directory.name == "TR1846_LOCALE":
        family_table = family_table[family_table.nel_vecchio_TR1846]
    groups = family_table.groupby("family").size().rename("n_isin_catalogo").to_frame()
    groups["mesi_candidata"] = pd.Series((rep>=0).sum(axis=0), index=families)
    groups["mesi_esito"] = pd.Series(observed.sum(axis=0), index=families)
    groups = groups.fillna(0).astype(int)
    groups["ultimo_rappresentante"] = pd.Series(names[rep[-1,rep[-1]>=0]], index=families[rep[-1]>=0])
    groups.to_csv(directory / "FAMIGLIE.csv")
    samples, quality = [], []
    check_dates = {fits.date.min(),fits.loc[fits.date<JULY,"date"].max(),fits.loc[fits.date>=JULY,"date"].min(),fits.date.max()}
    for fit in fits.itertuples():
        i = dates.get_loc(fit.date)
        p = 5 if fit.model == "LOCALE_BASE" else 7
        weights = np.array([getattr(fit, f) for f in features[:p]])
        matured = np.flatnonzero(ends < min(knowledge[i], JULY))
        assert len(matured) == fit.n_train
        assert ends[matured[-1]] == fit.last_train_end < knowledge[i] < dates[i] < ends[i]
        if fit.date in check_dates:
            designs, targets, sample_weights = [], [], []
            for t in matured:
                design = x[t,observed[t],:p]
                actual = rankdata(y[t,observed[t]])
                designs.append(design - design.mean(axis=0))
                targets.append((actual - 0.5) / len(actual) - 0.5)
                sample_weights.append(np.full(len(actual), 1 / (len(actual)*len(matured))))
            ridge = Ridge(alpha=0.02, fit_intercept=False, solver="cholesky")
            ridge.fit(np.vstack(designs), np.concatenate(targets), sample_weight=np.concatenate(sample_weights))
            np.testing.assert_allclose(ridge.coef_, weights, atol=1e-10)
            samples.append([str(fit.date.date()),fit.model])
        score = x[i,:,:p] @ weights
        eligible = np.flatnonzero(rep[i] >= 0)
        order = sorted(eligible, key=lambda g: (-score[g], families[g]))[:2]
        fund_a, fund_b = names[rep[i,order]]
        assert fund_a != fund_b and families[order[0]] != families[order[1]]
        for lag in (0,1):
            saved = chosen.loc[(fit.date,fit.model,lag)]
            assert (saved.A,saved.B,saved.A_family,saved.B_family)==(fund_a,fund_b,*families[order])
        realized = y[i,observed[i]]
        ranks = pd.Series((rankdata(realized)-0.5)/len(realized),index=np.flatnonzero(observed[i]))
        chosen_rank = ranks.reindex(order)
        quality.append(dict(date=fit.date, period="STORIA" if fit.date<JULY else "LUG_OTT", model=fit.model,
                    measured=len(realized), spearman=spearmanr(score[observed[i]],realized).statistic,
                    top2_percentile=chosen_rank.mean() if chosen_rank.notna().all() else np.nan,
                    top2_hits=int((chosen_rank>=.75).sum()),top2_measured=int(chosen_rank.notna().sum())))
    quality = pd.DataFrame(quality)
    quality.to_csv(directory/"QUALITA_RANKING.csv",index=False,float_format="%.11g")
    contrasts = []
    rng = np.random.default_rng(6411)
    for (period, metric), group in quality.melt(
            id_vars=["date","period","model"], value_vars=["spearman","top2_percentile"],
            var_name="metric").groupby(["period","metric"]):
        paired = group.pivot(index="date", columns="model", values="value").dropna()
        difference = (paired.LOCALE_ACC - paired.LOCALE_BASE).to_numpy()
        n = len(difference)
        low, high = np.nan, np.nan
        if n >= 24:
            starts = rng.integers(n, size=(5000, (n + 5) // 6))
            idx = (starts[:,:,None] + np.arange(6)) % n
            sampled = difference[idx.reshape(5000, -1)[:,:n]].mean(axis=1)
            low, high = np.quantile(sampled,[.025,.975])
        contrasts.append(dict(period=period,metric=metric,paired=n,mean_delta=difference.mean(),
                              acc_better=int((difference>1e-12).sum()),acc_worse=int((difference< -1e-12).sum()),
                              block6_low=low,block6_high=high))
    pd.DataFrame(contrasts).to_csv(directory/"DIFFERENZE_RANKING.csv",index=False,float_format="%.11g")
    for _, fit in fits[fits.date>=JULY].groupby("model"):
        assert fit[features].nunique().le(1).all()
    return dict(months=len(dates), first=str(dates[0].date()), last=str(dates[-1].date()),
                available_family_months=int(np.sum(counts)), observed_family_months=int(observed.sum()),
                families_ever_eligible=len(cols), families_ever_labelled=int(observed.any(axis=0).sum()),
                families_in_latest_fit=int(observed[ends<pd.Timestamp("2026-11-13")].any(axis=0).sum()),
                duplicate_family_months=0, duplicate_slots=0, checked_model_months=len(fits),
                independent_refits=samples, eligible_latest=int(counts[-1]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--work",type=Path)
    parser.add_argument("--inputs",type=Path)
    args = parser.parse_args()
    reg = pd.read_csv(RESULTS / "CATALOGO_TR.csv").set_index("isin",verify_integrity=True)
    stats = {folder.name:audit_panel(folder,reg) for folder in (RESULTS,RESULTS/"TR1846_LOCALE")}
    admitted = reg[reg.status.eq("AMMISSIBILE")]
    stats["registry"] = dict(isin=len(reg), status=reg.status.value_counts().to_dict(),
                             families=admitted.family.nunique(), quoted=int(admitted.price_days.gt(0).sum()),
                             family_quoted=admitted.loc[admitted.price_days.gt(0),"family"].nunique(),
                             price_sources=admitted.price_source.fillna("ASSENTE").value_counts().to_dict())
    out=RESULTS / "QA.json"
    if args.work and args.inputs:
        stats["sources"] = source_manifest(args.work,args.inputs,reg)
    elif out.exists():
        stats["sources"] = json.loads(out.read_text()).get("sources",{})
    out.write_text(json.dumps(stats,indent=2,ensure_ascii=False)+"\n")
    print(json.dumps(stats,ensure_ascii=False))


if __name__ == "__main__":
    main()
