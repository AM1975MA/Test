"""Independent audit of ET73-75. Reuses raw inputs and the pre-existing ETF execution engine.
No ET73 module is imported. Requires the ET64_ROOT prepared by replica.sh.
"""
from pathlib import Path
import os, sys
import numpy as np
import pandas as pd
from scipy.special import expit

HERE = Path(__file__).resolve().parent
ET = HERE.parent
ROOT = Path(os.environ["ET64_ROOT"])
M = ["USA", "EU", "TR"]
X = ["preference", "r21", "r63", "vol", "rise", "ratio", "peak", "continuity"]
K = ["market", "mi"]
S = ["base", "cost", "lag", "joint"]
def read(f):
    return pd.read_csv(ET / f, float_precision="round_trip")

def eq(x, y, tol=1e-10):
    np.testing.assert_allclose(x, y, rtol=0, atol=tol, equal_nan=False)

def sample(seed, n, length, repeats):
    rng = np.random.default_rng(seed)
    starts = rng.integers(0, n, size=(repeats, (n + length - 1) // length))
    seq = np.repeat(starts, length, axis=1)[:, :n]
    return (seq + (np.arange(n) % length)) % n

def solve_fits(train, test, count, cols, logit=False):
    # Equally weighted markets. Construct the weighted design from market slices.
    im = np.array([M.index(v) for v in train.market])
    a = train[X].to_numpy()
    f = test[X].to_numpy()
    outcomes = train[cols].to_numpy()
    scale = np.empty((len(count), 3, len(cols)))
    w = np.empty(count.shape)
    for m in range(3):
        ix = im == m
        group = count[:, ix].astype(float)
        assert np.all(group.sum(axis=1) > 0)
        q = group / group.sum(axis=1, keepdims=True)
        scale[:, m] = np.sqrt(q @ (outcomes[ix] ** 2))
        w[:, ix] = q / 3.
    assert scale.min() > 0 and np.isfinite(a).all() and np.isfinite(f).all()
    mu = w @ a
    centered = a[None] - mu[:, None]
    sd = np.sqrt(np.einsum("bn,bnp,bnp->bp", w, centered, centered))
    sd[sd < 1e-10] = 1.
    def design(center, intercept):
        input_array = np.clip(center / sd[:, None], -3, 3)
        return np.concatenate([input_array, np.broadcast_to(intercept, (len(count), *intercept.shape))], axis=2)
    A = design(centered, np.eye(3)[im])
    B = design(f[None] - mu[:, None], np.eye(3))
    wt = (w[:, :, None] * A).transpose(0, 2, 1)
    penalty = np.diag([1.] * len(X) + [.1] * 3)
    target = np.clip(outcomes[None] / scale[:, im], -3, 3)
    ridge = np.linalg.solve(wt @ A + penalty, wt @ target)
    forecasts = (B @ ridge) * scale
    if not logit:
        return forecasts[:, :, 0]
    # Penalized IRLS with adjusted responses and an independent stopping check.
    sign = np.where(np.abs(outcomes[:, 0]) <= 1e-9, .5, outcomes[:, 0] > 0)
    beta = np.zeros((len(count), A.shape[2], 1))
    for _ in range(30):
        z = A @ beta
        prob = expit(z)
        v = prob * (1.-prob)
        next_beta = np.linalg.solve(wt @ (A * v) + penalty / 4,
                                    wt @ (v * z + sign[None, :, None] - prob))
        if np.max(np.abs(beta - next_beta)) < 1e-12:
            beta = next_beta
            break
        beta = next_beta
    else:
        raise ArithmeticError("IRLS")
    return forecasts, expit(B @ beta)[:, :, 0]

def refit(i, training, current):
    assert set(current.market) == set(M) and len(current) == 3
    assert (current.known < current.date).all() and (current.cutoff < current.date).all()
    assert training.mi.max() == i-2 and training.end.max() < current.month.iloc[0] + "-01"
    test = current.set_index("market").loc[M]
    freq = []
    for m in M:
        last = training[training.market == m].nlargest(12, "mi")
        freq.append((1 + (last.days > 5).sum()) / (2 + len(last)))
    data = training.loc[training.common].copy()
    draw = sample([671216, i], i-1, 6, 500)
    mult = np.vstack([np.ones(i-1, int)] + [np.bincount(d, minlength=i-1) for d in draw])
    weights = mult[:, data.mi.to_numpy()]
    forecasts, prob = solve_fits(data, test, weights, ["NETTO", "early"], True)
    cond = data.days.to_numpy() > 5
    support = np.column_stack([weights[:, cond & (data.market.to_numpy() == m)].sum(1) for m in M])
    ok = support.min(axis=1) > 0
    late = np.zeros_like(prob)
    late[ok] = solve_fits(data[cond], test, weights[ok][:, cond], ["late"])
    discounted = late * np.array(freq)
    if not ok.all():
        discounted[~ok] = solve_fits(data, test, weights[~ok], ["late"])
    assert ok[0]
    direct, early = forecasts.transpose(2, 0, 1)
    split = early + discounted
    out = test[["mi", "month", "date"]].assign(
        p=prob[0], g0=direct[0], g1=early[0], g2=discounted[0], g3=split[0],
        info=late[0], surv=freq, n=len(data), fallback=(~ok).sum())
    for name, gain in [("early",early), ("late",discounted), ("gain",split)]:
        out[name+"_05"], out[name+"_95"] = np.percentile(gain[1:], [5,95], axis=0)
    for name, gain in [("NETTO", direct), ("DUE", split)]:
        support = (prob > .5) & (gain > 0)
        count = support[1:].sum(axis=0)
        out["count_" + name] = count
        out[name] = support[0] & (count >= 375)
    return out.reset_index()

def fit_origins(panel):
    total = []
    for i in range(24, 82):
        month = str(pd.Period("2020-01", "M") + i)
        train = panel[(panel.mi <= i-2) & (panel.end < month + "-01")]
        current = panel.loc[panel.mi == i, ["market", "mi", "date", "month", "known", "cutoff"] + X]
        total.append(refit(i, train, current))
    estimates = pd.concat(total).set_index(K).sort_index()
    old = read("et67/out/predictions.csv").query('model == "NETTO"').set_index(K).sort_index()
    assert estimates.index.equals(old.index) and len(old) == 174
    eq(estimates.p, old.p)
    eq(estimates.g0, old.gain)
    eq(estimates.n, old.n, 0)
    eq(estimates.count_NETTO, old.joint, 0)
    assert estimates.NETTO.equals(old.active)
    return estimates

def validate_signals(s, labels):
    plans = pd.read_csv(ROOT / "et12/dati/piani.csv", float_precision="round_trip")
    for m in M:
        p = plans.loc[(plans.market == m) & plans.a.notna() & plans.b.notna()
                      & (plans.date < "2026-11-02")].sort_values("date")
        assert p.date.is_unique and (p.known < p.date).all()
        def roles(row):
            return [row.a, row.b] if row.weight_a >= .5 else [row.b, row.a]
        with np.load(ROOT / f"et20/dati/{m}.npz") as raw:
            dates = pd.DatetimeIndex(raw["dates"]).strftime("%Y-%m-%d")
            tickers = pd.Index(raw["names"])
            close = raw["close"]
        base = p.groupby(p.date.str.slice(0, 7)).first()
        starts = list(base.date) + ["2026-11-02"]
        assert len(starts) == 83
        for i in range(82):
            r, y = s.loc[m, i], labels.loc[m, i]
            assert starts[i] == r.date == y.date and starts[i+1] == y.end
            plan = base.loc[r.month]
            assert r.known == plan.known and r.prior == plan.prior
            pair = roles(plan)
            assert pair == [r.fav, r.other]
            eq(max(plan.weight_a, 1-plan.weight_a), r.preference)
            changed = [v.date for v in p[(p.date > r.date) & (p.date < y.end)].itertuples()
                       if roles(v) != pair]
            event = changed[0] if changed else y.end
            q = dates.get_loc(r.date)
            assert q >= 64 and dates[q-1] == r.cutoff and r.prior <= r.cutoff
            assert event == y.event and dates.get_loc(event)-q == y.days
            assert dates[q+min(y.days, 5)] == y.cut and bool(changed) == y.reset
            ids = tickers.get_indexer(pair)
            assert min(ids) >= 0
            values = np.log(np.where(close[q-64:q, ids] > 0, close[q-64:q, ids], np.nan))
            returns = pd.DataFrame(values).diff().iloc[1:]
            left, right = returns.dropna().to_numpy().T
            a, b = returns.tail(21).dropna().to_numpy().T
            assert len(a) == r.n21 >= 15 and len(left) == r.n63 >= 45
            peaks = [col[np.isfinite(col)][-1] - np.nanmax(col) for col in values[-63:].T]
            expected = [(a-b).sum(), (left-right).sum(), (left-right).std(ddof=1),
                        (a>0).mean() - (b>0).mean(), np.log(left.std()/right.std()),
                        peaks[0] - peaks[1], np.sign(a-b).mean()]
            eq(expected, r[X[1:]].to_numpy(dtype=float))

def audit_forecasts():
    s = read("et64/out/signals.csv").set_index(K).sort_index()
    labels = read("et73/out/segments.csv").set_index(K).sort_index()
    old = read("et67/out/labels.csv").set_index(K).sort_index()
    assert labels.index.equals(s.index) and old.index.equals(s.index) and s.index.is_unique
    validate_signals(s, labels)
    assert old.common.equals(labels.common) and len(old) == 246
    eq(labels.total, old.NETTO)
    eq(labels.after, old.PIANO)
    eq(labels["first"] + labels.rest, old.NETTO)
    assert (labels.loc[labels.days <= 5, "rest"] == 0).all()
    panel = s.join(old[["end", "days", "NETTO", "common"]]).reset_index()
    panel["early"] = labels["first"].to_numpy()
    panel["late"] = panel.NETTO - panel.early
    estimates = fit_origins(panel)
    output = read("et73/out/forecast.csv").set_index(K).sort_index()
    assert estimates.index.equals(output.index)
    errors = {}
    for a,b in [("p","p"), ("direct","g0"), ("early","g1"), ("late","g2"), ("gain","g3"),
                ("conditional","info"), ("survival","surv")]:
        eq(output[a], estimates[b])
        errors[a] = np.abs(output[a] - estimates[b]).max()
    assert output.DUE.equals(estimates.DUE) and output.NETTO.equals(estimates.NETTO)
    eq(output.joint, estimates.count_DUE, 0)
    eq(output.joint_direct, estimates.count_NETTO, 0)
    eq(output.fallback, estimates.fallback, 0)
    for col in ["early_05","early_95","late_05","late_95","gain_05","gain_95"]:
        eq(output[col], estimates[col])
    print("Forecast maxima", errors, "fallback", estimates.fallback.max())
    print(estimates.assign(diff=estimates.NETTO != estimates.DUE).groupby("market")[["NETTO","DUE","diff"]].sum())
    return estimates, labels

def replace_weights(c, target, lo, hi, b):
    # Independently apply the pre-existing protection and cash rules.
    for j in range(lo, hi):
        if c.v[j] == .5 or not c.ok[j]:
            continue
        w = np.array([1-b,b])
        if c.susp[j].any():
            w = np.minimum(.5,w)
            w[c.susp[j]] = 0.
        target[j] = 0
        target[j,c.ids[j]] = w * c.u.factor[j]
        target[j,c.cash] = 1 - target[j,:c.cash].sum()
    return target

def check_orders(c, x, records, lo, hi):
    selection = (x.i >= lo) & (x.i < hi)
    j = np.flatnonzero(selection)
    assert list(records.date) == list(c.days[x.i[j]].strftime("%Y-%m-%d"))
    assert list(records.ticker) == list(c.names[x.j[j]])
    assert list(records.kind) == [x.tr[k]["kind"] for k in j]
    eq(records.notional, x.v[j], 1e-7)
    eq(records.fee, x.fee[j], 1e-7)
    rate = .003 if x.scenario in ("cost","joint") else .0015
    eq(records.fee, 1. + rate * records.notional.abs(), 1e-7)
    assert x.err < 2e-6
    return len(j)

def audit_segments(market):
    sys.path.insert(0,str(ROOT / "et35"))
    import common as C
    labels = read("et73/out/segments.csv").set_index(K)
    nav = read("et73/tables/paired_nav.csv.gz")
    orders = read("et73/tables/paired_orders.csv.gz")
    navs = dict(tuple(nav.groupby(K+["arm"])))
    fills = dict(tuple(orders.groupby(K+["arm"])))
    nr = nt = 0
    for m in [market]:
        c = C.load(m)
        for i in range(82):
            row = labels.loc[m, i]
            start, end = c.days.get_indexer([row.date, row.end])
            stop = c.days.get_loc(row.event)
            assert np.array_equal(c.bound[i:i+2], [start,end])
            assert (c.ids[start:stop] == c.ids[start]).all()
            trial = replace_weights(c, c.original.copy(), start, stop, .75)
            short = C.trim(c, end)
            alt = C.simulate(short, trial[:end+1], short.dist)
            eq(alt.nav[:start+1], c.unit.nav[:start+1], 2e-6)
            d = (alt.nav - c.unit.nav[:end+1]) * 100 / c.unit.nav[start]
            eq([row["first"], row.total, row.after], d[[min(start+5, stop),stop,end]])
            for rule, x in [("B75",alt), ("E14",c.unit)]:
                q = navs[m,i,rule]
                assert list(q.date) == list(c.days[start:end+1].strftime("%Y-%m-%d"))
                eq(q.nav, x.nav[start:end+1], 2e-6)
                f = fills.get((m,i,rule), orders.iloc[:0])
                assert (np.where(f.date < row.cut, "first", np.where(f.date < row.event, "rest", "after")) == f.part).all()
                nt += check_orders(c, x, f, start, end)
                nr += len(q)
    assert nr == (nav.market == market).sum() and nt == (orders.market == market).sum()
    return nr, nt

def plan_target(c, labels, selected, b=.75):
    target = c.original.copy()
    for i in selected:
        r = labels.loc[c.m, i]
        start, stop = c.days.get_indexer([r.date, r.event])
        assert 0 <= start < stop
        replace_weights(c, target, start, stop, b)
    return target

def account_measures(v, days):
    start = days[0]
    duration = (days[-1] - start).days / 365.2425
    growth = np.expm1((np.log(v[-1]) - np.log(v[0])) / duration)
    decline = np.min(v / pd.Series(v).cummax().to_numpy() - 1.)
    return growth, decline

def audit_accounts(estimates, labels):
    sys.path.insert(0,str(ROOT / "et35"))
    import common as C
    ids = ["market", "rule", "scenario"]
    summaries = read("et73/out/accounts.csv").set_index(ids+["year"])
    months = read("et73/out/monthly.csv").set_index(ids+["month"]).sort_index()
    annual = read("et73/out/annual.csv").set_index(ids+["year"])
    assert (len(summaries),len(months),len(annual)) == (180,4920,420)
    orders = 0
    for m in M:
        c = C.load(m)
        d = estimates.loc[m]
        nav = read(f"et73/tables/nav_{m}.csv.gz")
        fills = read(f"et73/tables/orders_{m}.csv.gz")
        ref_nav = read(f"et70/tables/nav_{m}.csv.gz")
        ref_fills = read(f"et70/tables/orders_{m}.csv.gz")
        for rule in ["E14","UNICA","NETTO","PARI","DUE"]:
            t, distance = c.original, c.dist
            if rule=="UNICA":
                t, distance = c.unica, np.full_like(c.dist, .055)
            if rule in ["NETTO","DUE"]:
                t = plan_target(c, labels, d.index[d[rule]])
            if rule=="PARI":
                t = plan_target(c, labels, d.index, .5)
            for sc in S:
                key = (m,rule,sc)
                x = C.simulate(c,t,distance,sc)
                def compare(frame,records):
                    a = frame[frame.rule == rule]
                    assert list(a.date) == list(c.days.strftime("%Y-%m-%d"))
                    eq(a[sc], x.nav, 2e-6)
                    o = records[(records.rule == rule) & (records.scenario == sc)]
                    return check_orders(c, x, o, 0, c.n)
                orders += compare(nav, fills)
                if rule in ["E14","UNICA","NETTO"]:
                    compare(ref_nav,ref_fills)
                for year in (2020,2022,2024):
                    k = c.days.searchsorted(str(year))
                    row = summaries.loc[(*key,year)]
                    eq([row.cagr,row.mdd], account_measures(x.nav[k:],c.days[k:]))
                    eq([row.start_nav, row.end_nav, row.fees], [x.nav[k],x.nav[-1],x.fee[x.i>=k].sum()], 2e-6)
                    assert row.orders == (x.i>=k).sum()
                month_nav = pd.Series(x.nav,index=c.days).groupby(c.days.to_period("M")).first()
                calendar = months.loc[key]
                assert list(calendar.index) == list(month_nav.index[:-1].astype(str))
                eq(calendar.logret, np.log(month_nav.to_numpy()[1:]/month_nav.to_numpy()[:-1]))
                eq(calendar.plan, np.log(x.nav[c.bound[1:]]/x.nav[c.bound[:-1]]))
                for year in range(2020,2027):
                    k = c.days.searchsorted(str(year))
                    h = min(c.n-1,c.days.searchsorted(str(year+1)))
                    row = annual.loc[(*key,year)]
                    eq([row.ret,row.mdd],[x.nav[h]/x.nav[k]-1,account_measures(x.nav[k:h+1],c.days[k:h+1])[1]])
    print("60 continuous accounts. Orders checked", orders)
    return summaries, months

def audit_random(estimates, labels, summary):
    sys.path.insert(0,str(ROOT / "et35"))
    import common as C
    accounts = read("et73/out/random_accounts.csv")
    comparison = read("et73/out/random.csv").set_index(["market","rule"])
    assert accounts.code.is_unique
    total_fills = 0
    for m in M:
        d=estimates.loc[m]
        k=int(d.DUE.sum())
        a=accounts[accounts.market==m].sort_values("trial")
        if k in (0,58):
            assert not len(a)
            continue
        assert list(a.trial) == list(range(1000))
        c=C.load(m)
        cal=read(f"et73/out/calendar_{m}.csv")
        assert list(cal.date)==list(c.days.strftime("%Y-%m-%d"))
        eq(cal.day,np.arange(len(c.days)),0)
        n=c.days.searchsorted("2022")
        rng=np.random.default_rng([751216,M.index(m)])
        for row in a.itertuples():
            months=d.index[np.sort(rng.choice(58,size=k,replace=False))]
            assert row.choices.split("|")==list(d.loc[months,"month"])
            assert row.selected==np.array_equal(d.index[d.DUE],months)
        nav_files=sorted((HERE/"tables").glob(f"checknav_{m}_*.csv.gz"))
        order_files=sorted((HERE/"tables").glob(f"checkorders_{m}_*.csv.gz"))
        assert len(nav_files)==len(order_files)
        checked=[]
        for nv,of in zip(nav_files,order_files):
            nav=pd.read_csv(nv, index_col="day",float_precision="round_trip")
            orders=pd.read_csv(of,float_precision="round_trip")
            eq(nav.index.to_numpy(),cal.day,0)
            assert set(nav.columns)==set(orders.code)
            eq(orders.fee,1.+.0015*orders.notional.abs(),1e-7)
            counts=orders[orders.day>=n].groupby("code").size()
            total_fills+=len(orders)
            for code in nav.columns:
                values=nav[code].to_numpy()
                row=a[a.code==code].iloc[0]
                assert counts[code]==row.orders and np.all(values>0)
                eq(values[-1],row.terminal,2e-6)
                eq(account_measures(values[n:],c.days[n:]),[row.cagr,row.mdd])
                checked.append(code)
                if row.trial%100==0 or row.trial==999:
                    selected=d.index[d.month.isin(row.choices.split("|"))]
                    x=C.simulate(c,plan_target(c,labels,selected),c.dist)
                    eq(values,x.nav,2e-6)
                    rec=orders[orders.code==code].rename(columns={"category":"kind"}).copy()
                    rec["date"]=cal.date.to_numpy()[rec.day]
                    check_orders(c,x,rec,0,c.n)
        assert sorted(checked)==sorted(a.code)
        for rule in ["E14","UNICA","NETTO","PARI","DUE"]:
            control=summary.loc[m,rule,"base",2022]
            row=comparison.loc[m,rule]
            eq(row.observed,control.cagr)
            eq(row.mdd,control.mdd)
            best=a.cagr>=control.cagr-1e-10
            assert row.at_least==best.sum() and row.both==(best & (a.mdd>=control.mdd-1e-10)).sum()
            eq(row["tail"],best.mean())
            eq([row["mean"],row["median"],row.p05,row.p95],[a.cagr.mean(),a.cagr.median(),*np.percentile(a.cagr,[5,95])])
        print("Random",m,"at least DUE",comparison.loc[(m,"DUE"),"at_least"])
    print("Fees on random orders",total_fills)

def audit_bands(estimates,labels,summaries,months):
    f = estimates.join(labels[["first","rest","total"]])
    score = pd.DataFrame({
        "total_netto":(f.total-f.g0)**2-(f.total-f.g3)**2,
        "total_zero":f.total**2-(f.total-f.g3)**2,
        "first_zero":f["first"]**2-(f["first"]-f.g1)**2,
        "rest_zero":f.rest**2-(f.rest-f.g2)**2}).unstack("market")
    book = months.reset_index().query("scenario=='base' and month>='2022-01'")
    matrix = book.pivot(index="month", columns=["rule","market"], values="logret")
    delta = pd.concat({v:matrix.DUE-matrix[v] for v in ["UNICA","E14","NETTO"]},axis=1)*1200
    intervals = read("et73/out/intervals.csv").set_index(["family","market","contrast","block"])
    assert len(intervals) == 63 and intervals.index.is_unique and (intervals.n==58).all()
    for family, frame in [("forecast",score),("account",delta)]:
        assert len(frame)==58
        values = frame.to_numpy()
        point = values.mean(0)
        sensitivity = np.sort(values,axis=0)[:-3].mean(0)
        for b in [3,6,12]:
            idx = sample(731216+b,58,b,12000)
            res = values[idx].mean(axis=1)-point
            scale = res.std(axis=0,ddof=1)
            keep = scale > 1e-12
            critical = np.percentile(np.abs(res[:,keep]/scale[keep]).max(axis=1),95)
            for i,(name,market) in enumerate(frame.columns):
                z = intervals.loc[family,market,name,b]
                assert z.constant == (not keep[i])
                width = critical * scale[i]
                eq([z.estimate,z.lo,z.hi,z.se,z.critical,z.without_top3],
                   [point[i],point[i]-width,point[i]+width,scale[i],critical,sensitivity[i]])
    checks=read("et73/out/checks.csv").set_index(["market","criterion"])
    assert len(checks)==48 and checks.index.is_unique
    def verify(m,criterion,value,success):
        row=checks.loc[m,criterion]
        eq(value,row.value)
        assert bool(row.passed)==success
    for m in M:
        sub=estimates.loc[m]
        diff=(sub.NETTO!=sub.DUE).sum()
        verify(m,"disagreement",diff,diff>=5)
        for name in ["total_netto","total_zero"]:
            v=intervals.loc[("forecast",m,name,6),"lo"]
            verify(m,"lo_"+name,v,v>0)
        for rule in ["NETTO","E14","UNICA"]:
            def values(method):
                sub=summaries.xs((m,method,2022),level=("market","rule","year"))
                return sub[["cagr","mdd"]].loc[S].to_numpy()
            gap=100*(values("DUE") - values(rule))
            verify(m,"cagr_"+rule,gap[0,0],gap[0,0]>=.5)
            verify(m,"stress_"+rule,gap[1:,0].min(),gap[1:,0].min()>=0)
            verify(m,"mdd_"+rule,-gap[:,1].min(),-gap[:,1].min()<=1)
            trimmed=delta[rule,m].nsmallest(55).mean()
            verify(m,"without_top3_"+rule,trimmed,trimmed>0)
        if sub.DUE.sum() in [0,58]:
            assert pd.isna(checks.loc[(m,"random"),"passed"])
        else:
            trials=read("et73/out/random_accounts.csv")
            estimate=summaries.loc[(m,"DUE","base",2022),"cagr"]
            rate=(trials.loc[trials.market==m,"cagr"]>=estimate-1e-10).mean()
            verify(m,"random",rate,rate<=.05)
    print("Checked 63 interval rows and 48 criteria")

if __name__=="__main__":
    from concurrent.futures import ProcessPoolExecutor
    import multiprocessing as mp
    if not __debug__:
        raise RuntimeError("Enable assertions")
    with ProcessPoolExecutor(3,mp_context=mp.get_context("fork")) as pool:
        episodes = pool.map(audit_segments,M)
        estimates,labels=audit_forecasts()
        summaries,months=audit_accounts(estimates,labels)
        audit_bands(estimates,labels,summaries,months)
        audit_random(estimates,labels,summaries)
        print("Episode NAV and order checks",np.sum(list(episodes),axis=0))
