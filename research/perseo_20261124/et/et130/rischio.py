"""ET130 L11, L12 and ET99 at the first F7 renewal. From et/, --lock then --score."""
import argparse
import hashlib
import os
from pathlib import Path
import sys
import tempfile

sys.dont_write_bytecode = True
sys.path.insert(0, 'et129')
import lock129 as source
import numpy as np
import pandas as pd

LOCK = Path('et130/lock')
OUT = Path('et130/out')
PLANS = ('UNICA', 'PO_equal')
MARKETS = ('USA', 'EU', 'TR')
INPUTS = {
    'et129/lock129.py': 'd7d69e3669664880c74208ff55dc72dcb7a3c4fcbb57571ae5d6b679891ab663',
    'et129/inputs.sha256': '845851fe44a432318a316fb907aeee8425447a05faaf264ba93e3ca27f907822',
}
LABELS = {
    'et129/out/pairs.csv': '92daaa1b2d420a5cb7ed91af9c13b200e7c8bb5d89ae5354440f4cc34cf8cc46',
    'et99/out/scored_held.csv': '62fd835f0ead62a381adcfe5dcee6353e26ac31afa53de9af4721117fe662d7a',
}


def verify(paths):
    for path, digest in paths.items():
        with open(path, 'rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == digest, path


def as_csv(rows):
    return pd.DataFrame(rows).to_csv(index=False, float_format='%.17g', lineterminator='\n').encode()


def covariance(px):
    # A missing quote invalidates both adjacent returns. No filling or gap compression.
    px = np.where(np.isfinite(px) & (px > 0), px, np.nan)
    r = px[1:] / px[:-1] - 1
    r = r[np.isfinite(r).all(axis=1)]
    n = len(r)
    if n < max(10, .80 * (len(px) - 1)):
        return np.nan, n
    return np.cov(r.T, ddof=1)[0, 1] * 1e8, n


def predict(h):
    plans, names, dist, _, archive = source.build(h)
    assert tuple(plans) == PLANS
    days = pd.DatetimeIndex(h.raw['dates'])
    assert days.is_monotonic_increasing and days.is_unique
    columns = pd.Index(h.raw['names'])
    for row in archive[archive['size'].eq('base')].itertuples():
        plan, date = row.plan, row.date
        pk, tape, variants = plans[plan]
        k = h.days.get_loc(date)
        assert pk.q['events'][k]
        # Renewal is used only to delimit the evaluation, never as a feature.
        z = np.flatnonzero(pk.q['events'][k+1:])
        end = k + 1 + int(z[0]) if len(z) else None
        stop = min(end if end is not None else len(h.days), len(h.days)-1)
        assert stop > k
        u = names.get_indexer([row.a, row.b])
        j = columns.get_indexer([row.a, row.b])
        assert min(u) >= 0 and min(j) >= 0 and u[0] != u[1]
        assert [pk.q[tag][0, k] for tag in ['d1','d2']] == list(u)
        loc = days.get_loc(date)
        assert loc > 126 and days[loc-1] < h.days[k]
        pred = {}
        if plan == 'UNICA':
            for n in (63, 126):
                px = h.raw['open'][loc-n-1:loc, j]
                assert px.shape == (n+1, 2)
                pred['cov'+str(n)], pred['n'+str(n)] = covariance(px)
            pred['mix'] = .5 * (pred['cov63'] + pred['cov126'])
            pred['et99'] = row.pred
            pred['half'] = .5 * row.pred
        w = tape[k:stop, u]
        daily = dist['vol'][k:stop, u]
        # ET129 fixes the stop distance of the first session for position sizing.
        frozen = variants['insieme'][k:stop, u]
        updated = w * (.055 / daily)
        np.testing.assert_allclose(frozen, w * (.055 / daily[:1]), rtol=0, atol=1e-12)
        np.testing.assert_allclose(frozen[0], updated[0], rtol=0, atol=1e-12)
        assert np.all((updated >= -1e-12) & (updated <= w + 1e-12))
        assert np.all(updated[w == 0] == 0)
        # One independent check per plan using only the preceding 64 closes.
        for r in sorted({k, stop-1}):
            f = days.get_loc(h.days[r])
            assert days[f-1] < h.days[r]
            returns = np.diff(np.log(h.raw['close'][f-64:f, j]), axis=0)
            sd = [np.nanstd(x, ddof=1) if np.isfinite(x).sum() >= 50 else 0 for x in returns.T]
            np.testing.assert_allclose(np.clip(3*np.array(sd), .055, .12), daily[r-k],
                                       atol=1e-10, rtol=0)
        record = dict(market=h.m, month=date[:7], plan=plan)
        raw = as_csv([dict(date=date, a=row.a, b=row.b, **pred)])
        raw += as_csv(np.column_stack([w, daily, frozen, updated]))
        record['sha256'] = hashlib.sha256(raw).hexdigest()
        yield record, (row, k, end, j, pred, daily, w, frozen, updated)


def sizing(day, w, frozen, updated):
    target = .055 * w.sum(1)
    result = {}
    for key, x in [('simple', w), ('ref', frozen), ('new', updated)]:
        diff = 1e4 * ((x*day).sum(1) - target)
        diff[np.abs(diff) < 1e-5] = 0.
        amount = x.sum(axis=1)
        active = amount > 1e-12
        hhi = ((x[active] / amount[active, None])**2).sum(1)
        # Theoretical total absolute target movement of both ETFs within each plan.
        move = np.abs(np.diff(x, axis=0)).sum(1)
        result[key] = abs(diff).mean()
        result[key+'_ok'] = int((diff == 0).sum())
        result[key+'_over'] = int((diff > 0).sum())
        result[key+'_max'] = abs(diff).max()
        result[key+'_amount'] = 100 * amount.mean()
        result[key+'_hhi'] = hhi.mean() if len(hhi) else np.nan
        result[key+'_move'] = 100 * move.sum()
    assert result['new'] == 0
    return result


def score(h, group):
    pairs = source.rd('et129/out/pairs.csv').query('market == @h.m').set_index('date')
    labelled = source.rd('et99/out/scored_held.csv').query('market == @h.m and scored')
    labelled = labelled.set_index(['date','ticker'])
    days = pd.DatetimeIndex(h.raw['dates'])
    layers, weights, checks = [], [], []
    for rec, contents in group:
        row, k, end, j, pred, daily, w, frozen, updated = contents
        key = dict(market=h.m, month=rec['month'])
        weights.append(dict(**key, plan=row.plan, n=len(w), **sizing(daily,w,frozen,updated)))
        if row.plan != 'UNICA':
            continue
        check = dict(**key, renewal=int(end is not None))
        checks.append(check)
        if end is None:
            continue
        assert h.days[end] > h.days[k] and h.q['events'][end]
        ix = days.get_indexer(h.days[k:end+1])
        assert min(ix) >= 0
        actual, valid = covariance(h.raw['open'][np.ix_(ix,j)])
        check.update(days=end-k, valid=valid, prior63=pred['n63'], prior126=pred['n126'])
        if np.isfinite([actual, pred['mix']]).all():
            layers.append(dict(layer='L11', **key, n=1, ref=(actual-pred['cov63'])**2,
                               new=(actual-pred['mix'])**2, simple=actual**2))
            check.update(loss126=(actual-pred['cov126'])**2)
        pair = pairs.loc[row.date]
        assert (pair.a, pair.b) == (row.a, row.b)
        if not np.isfinite(pair.observed):
            continue
        assert abs(pred['et99'] - pair.forecast) < 1e-10
        idx = h.names.get_indexer([row.a, row.b])
        assert min(idx) >= 0
        dates = [labelled.loc[(row.date, x),'end'] for x in [row.a, row.b]]
        assert dates[0] == dates[1]
        l = h.days.get_loc(dates[0])
        assert k < end <= l
        def gap(t):
            assert h.q['observed'][np.ix_([k,t], idx)].all()
            r = h.q['O'][t,idx] / h.q['O'][k,idx] - 1
            return r[0] - r[1]
        assert abs(pair.observed-gap(l)) < 1e-8
        if not h.q['observed'][end,idx].all():
            continue
        observed = gap(end)
        check.update(early=int(end<l),monthly_ref=(100*(pair.observed-pred['et99']))**2,
                     monthly_new=(100*(pair.observed-pred['half']))**2,
                     monthly_zero=(100*pair.observed)**2)
        layers.append(dict(layer='F7', **key, n=1, ref=(100*(observed-pred['et99']))**2,
                           new=(100*(observed-pred['half']))**2, simple=(100*observed)**2))
    return layers, weights, checks


def main(measure):
    verify(INPUTS)
    verify({row.split()[1]: row.split()[0] for row in Path('et129/inputs.sha256').read_text().splitlines()})
    if measure:
        verify(LABELS)
    LOCK.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    layers, weights, checks = [], [], []
    with tempfile.TemporaryDirectory() as work:
        os.environ['ET79_Q'] = work
        import core79
        core79.restore()
        import engine96
        for m in MARKETS:
            with engine96.data(m) as h:
                group = list(predict(h))
                fingerprint = as_csv([rec for rec, _ in group])
                path = LOCK / ('rischio_'+m+'.csv')
                assert len(group) == 116
                if not measure:
                    path.write_bytes(fingerprint)
                    continue
                assert path.read_bytes() == fingerprint
                a, b, c = score(h, group)
                layers += a
                weights += b
                checks += c
    if not measure:
        return
    assert len(weights) == 348 and len(checks) == 174
    details = pd.DataFrame(weights)
    for (m,t), g in details.groupby(['market','month']):
        assert len(g) == 2 and g.n.nunique() == 1
        layers.append(dict(layer='L12', market=m, month=t, n=int(g.n.sum()),
                           **g[['ref','new','simple']].mean().to_dict()))
    scores = pd.DataFrame(layers).sort_values(['layer','market','month'])
    assert not scores.duplicated(['layer','market','month']).any()
    assert np.isfinite(scores[['ref','new','simple']].values).all()
    assert len(scores.query("layer=='F7'")) == 170
    for name, rows in [('', scores), ('_piani', details), ('_diagnosi', checks)]:
        (OUT / ('rischio'+name+'.csv')).write_bytes(as_csv(rows))
    print(scores.groupby(['layer','market']).agg({'n':['size','sum'],'ref':'mean','new':'mean','simple':'mean'}))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    action = p.add_mutually_exclusive_group(required=True)
    action.add_argument('--lock', action='store_true')
    action.add_argument('--score', action='store_true')
    main(p.parse_args().score)
