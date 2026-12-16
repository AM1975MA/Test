"""AD01, data audit of frozen df4dc2f. No Perseo execution module is imported.

Run directly with Python 3.12. To repeat the BON fits, restore et46/out/signals.csv
from the authorised private archive identified by et55/inputs.sha256 or use replica.py. Never commit it.
Without that input chronology, labels and non-BON fits are still checked, and the
missing independent BON replay is explicitly marked. All dates are calendar dates,
not exchange timestamps or proof of historical vendor publication.
"""
import os
for var in ('OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'OMP_NUM_THREADS'):
    os.environ[var] = '1'
from pathlib import Path
import hashlib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
ET = ROOT.parent
SIG = Path(os.environ.get('AD01_SIGNALS', ET / 'et46/out/signals.csv'))
SIG_SHA = '1e25e7310340596eeea82ec7fc36a7f29682614a2dfd0f60af3a535e815aeafa'
PAIR = 'gap21 gap63 gap126 vol rho ratio divers resilience drawgap confirm'.split()
MACRO = 'spy size duration gold broadcmd reits cyclical eu_sectors'.split()
BOND = ['hy', 'ig', 'tips']
KEY = ['market', 'month', 'date', 'end']
DATEKEY = ['market', 'date']
NUM = ['w', 'pred', 'prob', 'A', 'B']
MONTH = pd.period_range('2020-01', '2026-10', freq='M').astype(str)


def read(name, series=55):
    return pd.read_csv(ET / f'et{series}/out/{name}.csv', float_precision='round_trip')


def same(a, b):
    np.testing.assert_allclose(np.asarray(a, float), np.asarray(b, float),
                               atol=1e-10, rtol=0, equal_nan=False)


def inputs():
    s = read('signals32', 35)
    c = read('context', 40)
    e = read('episodes', 35)
    assert len(s) == len(c) == 246 and len(e) == 1230
    assert not s.duplicated(['month', 'market']).any()
    assert not e.duplicated(['month', 'market', 'rule']).any()
    assert (s.cutoff < s.date).all() and (s.date < s.end).all()
    assert (s.month == s.date.str[:7]).all()
    assert (c.USA_latest < c.date).all() and (c.EU_latest < c.date).all()
    # Rebuild labels independently from the three episode paths.
    raw = e.pivot(index=KEY, columns='rule', values=['logret', 'floor'])
    gap = raw.logret['90_10'] - raw.logret.Solo
    D = raw.logret['50_50'] - raw.logret.Solo + .5 * (raw.floor['50_50'] - raw.floor.Solo)
    y = pd.DataFrame({'net': gap.mask(gap.abs() <= 1e-12, 0.), 'D': D}).reset_index()
    y['event'] = (y.net > 0).astype(int)
    a = s.merge(c, on=['month','market','date','fav','other'], validate='1:1')
    a = a.merge(y, on=KEY, validate='1:1')
    assert len(a) == 246
    if SIG.exists():
        assert hashlib.sha256(SIG.read_bytes()).hexdigest() == SIG_SHA
        q = pd.read_csv(SIG, float_precision='round_trip')
        assert len(q) == 169 and (q.fx < q.close).all() and (q.close < q.date).all()
        a = a.merge(q[['date', 'close'] + BOND], on='date', validate='m:1')
        assert len(a) == 246 and (a.close == a.USA_latest).all()
    a['mi'] = MONTH.get_indexer(a.month)
    for _, u in a.groupby('market'):
        u = u.sort_values('mi')
        assert u.mi.tolist() == list(range(82))
        assert u.end.tolist() == u.date.tolist()[1:] + ['2026-11-02']
    return a.sort_values(['mi', 'market'], ignore_index=True)


def robust(x, y, test, ridge):
    """IRLS on augmented least squares, separate weights per objective."""
    w = np.ones(len(x))
    penalty = np.diag(np.sqrt(ridge))
    target = np.vstack((y, np.zeros((len(ridge), y.shape[1]))))
    for k in range(101):
        scale = np.sqrt(np.r_[w, np.ones(len(ridge))])[:, None]
        mat = np.vstack((x, penalty))
        beta = np.linalg.lstsq(mat * scale, target * scale, rcond=None)[0]
        errors = np.sqrt(np.sum((y - x @ beta) ** 2, axis=1))
        if k == 0:
            limit = max(1e-12, 1.5 * np.median(errors))
        next_w = np.minimum(1, limit / np.maximum(errors, 1.e-30))
        if np.max(np.abs(w - next_w)) < 1.e-8:
            return test @ beta, k
        w = next_w
    raise RuntimeError('No IRLS convergence')


def refit(past, current, fields):
    """Only mature training features/labels and current features can enter."""
    groups = sorted(past.market.unique())
    counts = past.groupby('market').size().loc[groups]
    assert counts.nunique() == 1
    x = past[fields].to_numpy(float)
    mu, sd = x.mean(axis=0), x.std(axis=0)
    sd[sd < 1e-10] = 1

    def design(rows):
        z = np.clip((rows[fields].to_numpy(float) - mu) / sd, -3, 3)
        base = np.column_stack((np.ones(len(rows)), z))
        return np.hstack([base] + [base * rows.market.eq(m).to_numpy()[:, None] for m in groups])

    mat, new = design(past), design(current)
    penal = np.r_[0, np.full(len(fields), len(x)), np.repeat(counts, len(fields) + 1)]
    rms = np.sqrt((past.D ** 2).groupby(past.market).mean())
    div = past.market.map(rms).to_numpy()
    d = past.D.to_numpy() / div
    labels = [np.column_stack((np.maximum(d, 0)**2, np.minimum(d, 0)**2)),
              (past.net.to_numpy() / div)[:, None], past[['event']].to_numpy(float)]
    fits = [robust(mat, z, new, penal) for z in labels]
    ab, delta, prob = [f[0] for f in fits]
    clipped = np.maximum(0, ab)
    weight = np.divide(clipped[:, 0] / 2, clipped.sum(1),
                       out=current.base_w.to_numpy(copy=True), where=clipped.sum(1) > 0)
    return np.column_stack((weight, delta[:, 0] * current.market.map(rms).to_numpy(),
                            np.clip(prob[:, 0], .01, .99), ab)), max(f[1] for f in fits)


def validate_weights(base, forecasts):
    assert len(forecasts) == 928 and not forecasts.isna().any().any()
    assert not forecasts.duplicated(['market', 'group', 'model', 'mi']).any()
    assert (forecasts.until < forecasts.date).all() and (forecasts.date < forecasts.end).all()
    episodes, sel = read('episodes'), read('selection')
    assert not sel.duplicated(['group','date']).any() and (sel.cutoff < sel.date).all()
    assert not episodes.duplicated(['group','mi']).any()
    expected = []
    for group in ['BASE', 'S175', 'S191']:
        if group == 'BASE':
            panel = base.copy()
        else:
            panel = base[base.market == 'EU'].copy()
            eu = panel[panel.mi >= 24]
            earlier = panel[panel.mi < 24]
            a = episodes[episodes.group == group].rename(columns={'diff':'net'})
            a = a.merge(sel[sel.group == group], on=['group','month','date','end'], validate='1:1')
            ids = ['mi','month','date','end','cutoff']
            replace = PAIR + ['D','net','event','fav','other']
            later = eu.drop(columns=replace).merge(a[ids+replace], on=ids, validate='1:1')
            assert len(later) == 58
            panel = pd.concat([earlier,later]).sort_values('mi')
        f = forecasts[forecasts.group == group]
        for (model, train), forecasts_sub in f.groupby(['model','train']):
            fields = PAIR + MACRO + (BOND if model.endswith('BON') else [])
            names = train.split('+')
            assert names == (['EU','TR','USA'] if model[0] == 'P' else [forecasts_sub.market.iloc[0]])
            data = panel[panel.market.isin(names)]
            assert len(data) == 82 * len(names)
            for i, sub in forecasts_sub.groupby('mi'):
                past = data[data.mi < i - 1]
                obs = data[data.mi == i].sort_values('market')
                sub = sub.sort_values('market')
                assert len(past) == (i-1)*len(names) and past.end.max() < obs.date.min()
                assert (sub.until == past.end.max()).all()
                must_match = KEY + ['fav','other']
                assert obs[must_match].values.tolist() == sub[must_match].values.tolist()
                same(obs[['net','event','D']], sub[['net','event','D']])
                if model.endswith('BON') and not SIG.exists():
                    continue
                vals, steps = refit(past, obs[['market','base_w']+fields], fields)
                same(vals, sub[NUM])
                assert (sub.steps == steps).all()
                for r, err in zip(sub.itertuples(), np.abs(vals - sub[NUM].to_numpy())):
                    expected.append(dict(market=r.market, group=group, model=model, date=r.date,
                                         err=err.max(), err_w=err[0], err_pred=err[1], err_prob=err[2]))
    out = pd.DataFrame(expected)
    assert len(out) == (928 if SIG.exists() else 464)
    return out


def check_pair_inputs(n, fit):
    """AD01 supplementary evidence from pair_* tables archived after the freeze.

    Each monthly M6 fit uses only earlier, mature pairs with both targets.
    This checks counts, distinct origin months and latest maturity at each fit.
    No date, target, or initial fit from the frozen files is changed.
    """
    parts = sorted((ET/'et55/tables').glob(f'pair_{n}_*.csv.gz'))
    if not parts:
        return dict(pair_rechecked=0, status='missing_supplement')
    assert len(parts) == 2
    data = pd.concat([pd.read_csv(x) for x in parts], ignore_index=True)
    assert not data.duplicated(DATEKEY+['a','b']).any()
    assert (data.known < data.date).all() and (data.date < data.end).all()
    mature = data.dropna(subset=['y', 'dd']).sort_values('end').reset_index(drop=True)
    month_count = (~mature.date.str[:7].duplicated()).cumsum()
    for r in fit.itertuples():
        size = int(mature.end.searchsorted(r.month+'-01', side='left'))
        assert size == r.n_train and size > 0
        assert month_count.iat[size-1] == r.n_months
        assert mature.end.iat[size-1] == r.max_maturity
    december = data[(data.market=='TR') & (data.date=='2023-12-04')]
    return dict(pair_rechecked=len(fit), status='matched',
                pairs_total=len(data), pairs_without_both_targets=len(data)-len(mature),
                tr_20231204_pairs=len(december), tr_20231204_y=int(december.y.count()))


def f7_checks(n, base):
    """Trace maturities and decisions from records, not private fitted functions."""
    rank, pair, scores, plans, cov, prop = [
        read(f'{name}_{n}') for name in ('rank_fit','pair_fit','scores','plans','coverage','proposals')]
    assert len(plans) == len(cov) == 272 and not plans.duplicated(DATEKEY).any()
    assert not prop.duplicated(DATEKEY).any()
    assert not rank.duplicated(['month','method']).any()
    assert not pair.duplicated(['month','objective']).any()
    assert not scores.duplicated(['date','ticker']).any()
    assert (rank.max_end < rank.month + '-01').all()
    assert ((pd.PeriodIndex(rank['first'], freq='M') + 5).astype(str) == rank['last']).all()
    assert (pair.max_maturity < pair.month + '-01').all() and (pair.n_months >= 12).all()
    assert (scores.known < scores.date).all() and (scores.date < scores.native_end).all()
    assert (plans.known < plans.date).all()
    assert (prop.known < prop.date).all() and (prop.date < prop.end).all()
    assert scores.groupby('date').active.nunique().eq(1).all()
    assert not scores.loc[scores.active, ['D_LIST','ridge_raw','top_raw','native_logret']].isna().any().any()
    assert len(scores.merge(base[base.market == 'EU'][['date','end']],
                            left_on=['date','native_end'],right_on=['date','end'],
                            validate='m:1')) == len(scores)
    for t in prop.itertuples():
        hist = prop[(prop.end < t.date[:7]+'-01') & prop.net.notna()]
        assert t.n_pool_train == len(hist) and t.n_local_train == (hist.market == t.market).sum()
        assert t.n_months == hist.date.str[:7].nunique()
        assert t.calibrated == (t.n_months >= 12 and t.n_local_train >= 8)
        if len(hist):
            assert hist.end.max() == t.last_maturity
        else:
            assert pd.isna(t.last_maturity)
    a = plans.merge(cov, on=DATEKEY+['known'], validate='1:1')
    assert len(a) == len(plans)
    a = a[(a.date >= '2022-01-01') & (a.date < '2026-11-01')].copy()
    a['month'] = a.date.str[:7]
    assert len(a) == 194 and (a.loc[a.proposal,'active']).all()
    # proposed_a,b already reflect the decision filter. The raw candidate
    # before that filter lives in proposals_*.csv under a,b.
    c = a[a.proposal].merge(prop, on=DATEKEY+['known','calibrated'], suffixes=('_book','_raw'), validate='1:1')
    assert len(c) == len(prop)
    z = c[c.calibrated]
    same(z.score, z['mean'])
    same(z.prob_book, z.prob_raw)
    assert c.accepted.eq(c.calibrated & c['mean'].gt(0) & c.prob_raw.gt(.5)).all()
    for r in c.itertuples():
        assert {r.base_a, r.base_b} == {r.anchor_a,r.anchor_b}
        target = {r.a_raw,r.b_raw} if r.accepted else {r.anchor_a,r.anchor_b}
        assert target == {r.a_book,r.b_book} == {r.proposed_a,r.proposed_b}
    first = a.merge(base[base.mi >= 24], on=DATEKEY+['month'], validate='1:1')
    assert len(first) == 174
    assert (first.date == first.set_index(['market','month']).index.map(
        a.groupby(['market','month']).date.min())).all()
    for r in first.itertuples():
        assert {r.fav,r.other} == {r.old_a,r.old_b}
        if n == 159:
            assert {r.fav,r.other} == {r.a,r.b}
    assert (a.changed == ((a.a!=a.old_a)|(a.b!=a.old_b))).all()
    rows = []
    for market, monthly in first.groupby('market'):
        d = a[a.market == market]
        q = c[c.market == market]
        rows.append(dict(check='F7', sample='F'+str(n), market=market,
                         observations=len(monthly), active_monthly=int(monthly.active.sum()),
                         active_all=int(d.active.sum()), plans=len(d),
                         extra_plans=len(d)-len(monthly),
                         months_with_extra=int(d.groupby('month').size().gt(1).sum()),
                         no_score_or_anchor=int(d.reason.eq('missing_score_or_anchor').sum()),
                         history_or_anchor=int(d.reason.eq('anchor_or_history').sum()),
                         eligible_but_off=int(((~d.active)&d.reason.eq('eligible')).sum()),
                         terminal=int(d.reason.eq('terminal').sum()),
                         proposals=len(q), calibrated=int(q.calibrated.sum()),
                         accepted=int(q.accepted.sum()), changed_vs_159=int(d.changed.sum()),
                         absent_raw_net=int(q.net.isna().sum()),
                         absent_accepted_net=int((q.accepted&q.net.isna()).sum()),
                         missing_raw_dates='|'.join(q.loc[q.net.isna(),'date']),
                         decision_cutoff_distinct=int((monthly.known!=monthly.cutoff).sum())))
    dates = scores.groupby('date').agg(pred=('D_LIST','count'),active=('active','all'))
    missing = scores[scores.native_logret.isna()]
    rows.append(dict(check='score_dates', sample='F'+str(n), market='EU',
                     observations=len(dates), dates_pred=int(dates.pred.gt(0).sum()),
                     active_monthly=int(dates.active.sum()), absent_target=len(missing),
                     absent_target_keys='|'.join(missing.date+'/'+missing.ticker),
                     absent_dates='|'.join(sorted(set(MONTH[24:])-set(dates.index.str[:7]))),
                     dates_no_fit='|'.join(dates.index[dates.pred.eq(0)])))
    rows.append(dict(check='timing_rank_pair', sample='F'+str(n),market='ALL',
                     observations=len(rank)+len(pair), n_rank_fit=len(rank), n_pair_fit=len(pair),
                     **check_pair_inputs(n, pair)))
    return rows


def main():
    panel = inputs()
    forecasts = read('forecasts')
    rows = []
    for n in (159,175,191):
        rows.extend(f7_checks(n, panel))
    for market, g in panel[panel.mi >= 24].groupby('market'):
        rows.append(dict(check='inputs',sample='BASE',market=market,observations=len(g),
                         min_joint63=int(g.joint63.min()),max_missing_127=int(g.miss127.max()),
                         missing_last_dates='|'.join(g.loc[g.misslast.gt(0),'date']),
                         missing_last=int(g.misslast.sum())))
    verified = validate_weights(panel, forecasts)
    for (m,group,model), u in forecasts.groupby(['market','group','model']):
        v = verified[(verified.market == m)&(verified.group == group)&(verified.model == model)]
        rows.append(dict(check='weights',sample=group,market=m,model=model,observations=len(u),
                         date_keys_and_labels_checked=len(u),independent_fit=len(v),
                         max_all_error=v.err.max(),max_w_error=v.err_w.max(),
                         max_pred_error=v.err_pred.max(),max_prob_error=v.err_prob.max(),
                         status='matched' if len(v)==len(u) else 'missing_private_signals'))
    dst = ROOT/'out'
    dst.mkdir(exist_ok=True)
    table = pd.DataFrame(rows)
    table.to_csv(dst/'check_dates.csv', index=False, float_format='%.6g')
    print(table.groupby('check').observations.sum().to_string())
    print('Independent fit:',len(verified),'of',len(forecasts))
    print(verified[['err','err_w','err_pred','err_prob']].max().to_string())


if __name__ == '__main__':
    main()
