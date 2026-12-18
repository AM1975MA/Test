"""ET130 cross-check from the Q plan calendar and unfilled archived prices.
Use from et/ after the score. No import of rischio.py or of ET129's sizing code.
"""
import os
import sys
import tempfile

import numpy as np
import pandas as pd

sys.dont_write_bytecode = True
sys.path[:0] = ['et126', 'et96', 'et79']
from build import data, plans, rd

MARKETS = ('USA', 'EU', 'TR')


def inputs():
    q = plans().reset_index().sort_values(['market', 'date'])
    q['renewal'] = q.groupby('market').date.shift(-1)
    pairs = rd('et129/out/pairs.csv').merge(
        q[['market','date','renewal','a','b']], on=['market','date','a','b'], validate='1:1')
    assert len(pairs) == 174
    return pairs


def check_open(m, h, pairs, table):
    op = pd.DataFrame(h['open'], index=pd.DatetimeIndex(h['dates']), columns=h['names'])
    covariance_error, spread_error = [], []

    def cov(px):
        ret = px.pct_change(fill_method=None).dropna()
        return ret.cov().iloc[0,1] * 1e8 if len(ret) >= max(10, .80*(len(px)-1)) else np.nan

    for z in pairs.dropna(subset=['renewal']).itertuples():
        w = op[[z.a,z.b]]
        k = w.index.get_loc(z.date)
        l = w.index.get_loc(z.renewal)
        actual, v63, v126 = cov(w.iloc[k:l+1]), cov(w.iloc[k-64:k]), cov(w.iloc[k-127:k])
        if np.isfinite([actual, v63, v126]).all():
            row = table.loc[(m,z.date[:7],'L11')]
            observed = np.array([row.ref,row.new,row.simple])
            expected = np.array([(actual-v63)**2,(actual-.5*v63-.5*v126)**2,actual**2])
            covariance_error.append(np.max(abs(observed-expected)/np.maximum(abs(expected),1e-12)))
        if np.isfinite(z.observed):
            row = table.loc[(m,z.date[:7],'F7')]
            gap = (w.iloc[l] / w.iloc[k]).diff().iat[1] * -100
            observed = np.array([row.ref,row.new,row.simple])
            expected = np.array([(gap-100*z.forecast)**2,(gap-50*z.forecast)**2,gap**2])
            spread_error.append(np.max(abs(observed-expected)))
    assert max(covariance_error) < 1e-8 and max(spread_error) < 1e-8
    print(m, 'L11 n / max rel.', len(covariance_error), max(covariance_error),
          'F7 n / max abs.', len(spread_error), max(spread_error))
    return len(covariance_error), len(spread_error)


def check_size(m, h, pairs, native, po, result, table):
    px = pd.DataFrame(h['close'], index=pd.DatetimeIndex(h['dates']), columns=h['names'])
    max_error, n, count = 0., 0, 0
    for z in pairs.itertuples():
        k = native.days.get_loc(z.date)
        l = native.days.get_loc(z.renewal) if pd.notna(z.renewal) else len(native.days)-1
        u = native.names.get_indexer([z.a,z.b])
        assert min(u) >= 0
        weights = native.tape[k:l,u]
        loc = px.index.get_indexer(native.days[k:l])
        assert min(loc) >= 64
        controls = []
        for plan in ['UNICA','PO_equal']:
            w = weights if plan == 'UNICA' else np.repeat(weights.mean(1,keepdims=True),2,axis=1)
            v = z if plan == 'UNICA' else po.loc[(m,z.date)]
            prices = px[[v.a,v.b]].to_numpy()
            snapshots = []
            for j in loc:
                ret = np.diff(np.log(prices[j-64:j]), axis=0)
                d = [np.std(y[np.isfinite(y)],ddof=1)*3 if np.isfinite(y).sum()>=50 else .055
                     for y in ret.T]
                snapshots.append(np.clip(d,.055,.12))
            d = np.array(snapshots)
            row = result.loc[(m,z.date[:7],plan)]
            assert row.n == len(d)
            n += len(d)
            count += 1
            checks = []
            for tag,y in [('ref',w*.055/d[:1]), ('new',w*.055/d), ('simple',w)]:
                discrepancy = 1e4*np.sum(y*d-.055*w,1)
                discrepancy[np.abs(discrepancy)<1e-5] = 0
                checks.append(abs(discrepancy).mean())
                max_error = max(max_error,abs(checks[-1]-row[tag]))
                assert row[tag+'_ok'] == (discrepancy==0).sum()
                assert row[tag+'_over'] == (discrepancy>0).sum()
                np.testing.assert_allclose(row[tag+'_move'], 100*abs(np.diff(y,axis=0)).sum(),
                                           atol=1e-8,rtol=0)
            controls.append(checks)
        score = table.loc[(m,z.date[:7],'L12')]
        np.testing.assert_allclose([score.ref,score.new,score.simple],np.mean(controls,axis=0),
                                   atol=1e-7,rtol=0)
        assert score.n == 2*len(loc)
    assert max_error < 1e-7
    print(m, 'L12 plans / days / max abs.', count, n, max_error)
    return count, n


def main():
    pairs = inputs()
    po = rd('et127/out/plans.csv').query("rule=='PO'").set_index(['market','date'])
    result = rd('et130/out/rischio_piani.csv').set_index(['market','month','plan'])
    table = rd('et130/out/rischio.csv').set_index(['market','month','layer'])
    assert po.index.is_unique and table.index.is_unique and result.index.is_unique
    totals = np.zeros(4, dtype=int)
    with tempfile.TemporaryDirectory() as tmp:
        os.environ['ET79_Q'] = tmp
        import core79
        core79.restore()
        import engine96
        for m in MARKETS:
            sample = pairs[pairs.market==m]
            h = data(m)
            totals[:2] += check_open(m,h,sample,table)
            with engine96.data(m) as b:
                totals[2:] += check_size(m,h,sample,b,po,result,table)
    assert totals.tolist() == [154,170,348,6722]
    assert len(result)==348 and len(table)==154+170+174


if __name__ == '__main__':
    main()
