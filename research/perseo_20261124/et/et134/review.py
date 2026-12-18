"""ET134. Independent Newton fit and held-order audit, run with python -B."""
import argparse
import hashlib
import importlib.util
import itertools
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit

# Only the earlier independent ET132 archive loader and ET132 control orders.
spec = importlib.util.spec_from_file_location('audit132', 'et132/review.py')
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)
ROOT = Path('et134')
REFS = ['R', 'U', 'L07', 'ET90', 'VOL', 'ORIG']
D = np.array([1., 1/np.log2(3), *([0.]*8)])
BASE = -.25*np.log(np.arange(1,11))


def term(idx, features, outcomes, method):
    y = outcomes.loc[idx]
    if not y.valid.all():
        return None
    target = y.up.to_numpy(dtype=int)
    if method == 'H':
        target -= y.dn.to_numpy(dtype=int)
    p = [(i,j) for i,j in itertools.permutations(range(10), 2)
         if target[i] > target[j] and D[i] != D[j]]
    if not p:
        return None
    ix, jx = np.array(p).T
    weights = (target[ix]-target[jx])*np.abs(D[ix]-D[jx])
    return features[ix]-features[jx], BASE[ix]-BASE[jx], weights/weights.sum()


def estimate(training):
    # Newton with exact Hessian; L2 makes this objective strictly convex.
    b = np.zeros(5)
    if len(training) < 6:
        return b
    for _ in range(25):
        grad, hess = b.copy(), np.eye(5)
        for end,(x,offset,w) in training:
            r = expit(-(offset + x@b))
            grad -= (w*r)@x/len(training)
            hess += x.T@((w*r*(1-r))[:,None]*x)/len(training)
        if max(abs(grad)) < 1e-13:
            return b
        b -= np.linalg.solve(hess,grad)
    raise ArithmeticError('Newton did not converge')


def reconstruct():
    f,y,days = v.check_sources()
    rules = v.read('et130/lock/scelte.csv').query("layer == 'L04'").fillna({'last':''}).set_index(v.K)
    assert (rules['last'] < rules.cut).all() and len(rules)==174
    original = v.read('et132/lock/orders.csv.gz').set_index('row',verify_integrity=True)
    old = original.join(v.read('et132/b/orders.csv.gz').set_index('row',verify_integrity=True),validate='1:1')
    assert len(old)==58030 and old.notna().all().all()
    log,orders = [],[]
    clock = v.read(ROOT/'lock/clock.csv').set_index(v.K,verify_integrity=True)
    training = v.read(ROOT/'lock/training.csv').set_index(v.K,verify_integrity=True)
    assert len(clock)==174
    visited = set()
    m0,q0 = None,None
    for market,date,g,_,order,_ in v.forecasts(f,days):
        z = old.loc[g.index].copy()
        pd.testing.assert_frame_equal(order, z[order.columns], check_dtype=False)
        day = days.loc[(market,date)]
        q = day.cut
        choice = rules.loc[(market,date)]
        assert choice.cut == q
        if market != m0:
            previous = []
            m0,q0 = market,None
        if q != q0:
            q0 = q
            beta = {}
            for method in ('H','U'):
                series = []
                for end,idx,features in previous:
                    if end < q:
                        obs = term(idx,features,y,method)
                        if obs is not None:
                            series.append((end,obs))
                beta[method] = estimate(series)
                last = max([end for end,_ in series],default='')
                assert last < q
                log.append([market,q,method,len(series),last,*beta[method]])
        pool = z.ET90.nsmallest(20).index
        prod = z.ET90.loc[pool]*z.ORIG.loc[pool]
        r = prod.sort_values(kind='stable').index
        np.testing.assert_array_equal(z.R.loc[r],np.arange(1,21))
        tail = z[z.ET90>20]
        assert tail.R.equals(tail.ET90)
        idx = r[:10]
        rows = g.loc[idx]
        e = {'neutral':np.full(10,.5),'N':rows.N,'O':rows.sign,
             'N0':(rows.N+.5)/2,'O0':(rows.sign+.5)/2}[choice.selected]
        x = np.column_stack((-np.log(z.ET90.loc[idx]),-np.log(z.ORIG.loc[idx]),rows.lv,rows.A,e))
        # Standardize each input inside R's ten names. Never standardize over time.
        for col in x.T:
            if np.ptp(col)==0:
                col.fill(0)
            else:
                col[:] = ((col-col.mean()) / col.std(ddof=0)).clip(-3,3)
        assert np.isfinite(x).all()
        for method,b in beta.items():
            pos = np.argsort(-(BASE+x@b),kind='stable')
            z[method] = z.R.copy()
            z.loc[idx[pos],method] = np.arange(1,11)
        c = clock.loc[(market,date)]
        assert c.cut==q and c.n==len(g)
        assert c.orders==hashlib.sha256(np.array([z.index,z.H,z.U],dtype='<i4').tobytes()).hexdigest()
        assert c.features==hashlib.sha256(x.round(11).tobytes()).hexdigest()
        if day.complete:
            cuts = [a for a in days.loc[market].cut.unique() if day.end<a]
            if cuts:
                tr = training.loc[(market,date)]
                assert tr.cut==min(cuts) and tr.end==day.end and date<tr.end<tr.cut
                assert tr.valid==y.loc[idx,'valid'].sum()
                for meth in ('H','U'):
                    assert tr[meth]==(term(idx,x,y,meth) is not None)
                visited.add((market,date))
        orders.append(z)
        if day.complete:
            assert date<day.end
            previous.append((day.end,idx,x))
    assert visited==set(training.index)
    assert len(log)==120 and len(orders)==174
    return pd.concat(orders).sort_index(),log,days,y


def verify_locked(z,log):
    actual = v.read(ROOT/'lock/orders.csv.gz').set_index('row',verify_integrity=True)
    pd.testing.assert_frame_equal(actual,z[['H','U']],check_dtype=False)
    cols = ['market','cut','model','months','last','et90','orig','lv','A','E']
    fit = v.read(ROOT/'lock/fit.csv').fillna({'last':''})[cols].sort_values(cols[:3]).reset_index(drop=True)
    expected = pd.DataFrame(log,columns=cols).sort_values(cols[:3]).reset_index(drop=True)
    pd.testing.assert_frame_equal(fit.iloc[:,:5],expected.iloc[:,:5],check_dtype=False)
    err = np.abs((fit.iloc[:,5:]-expected.iloc[:,5:]).to_numpy()).max()
    assert err<1e-7
    print('ET134',len(log),'vectors, max absolute error',err, 'positions',actual.size)


def monthly(z,days,y):
    # No metric is computed for incomplete plans. Inspect all eight ET133 lists.
    control = v.read('et132/b/monthly.csv').set_index(['market','month','model'])
    table = []
    for (m,d),t in y.loc[z.index].groupby(v.K):
        if not days.at[(m,d),'complete']:
            continue
        sub = z.loc[t.index]
        present = t.valid.to_numpy()
        hit = t.up.to_numpy(dtype=int)
        loss = t.dn.to_numpy(dtype=int)
        full = present[sub.min(axis=1).to_numpy()<=10].all()
        month = d[:7]
        informative = 0 < hit.sum() < present.sum()
        for k,r in sub.items():
            idx = np.argsort(r.to_numpy())[:10]
            up,down = hit[idx],loss[idx]
            if k not in ('H','U'):
                old = control.loc[(m,month,k)]
                assert full==old.full and informative==old.informative
                assert (up[:2].sum(),down[:2].sum())==(old.up2,old.down2)
            if not full or month<'2024':
                continue
            t2 = (sum((a-b)*w for a,b,w in zip(up,down,D))/sum(D))
            w = 1/np.log2(2+np.arange(10))
            n10 = up@w/w[:int(hit.sum())].sum() if informative else np.nan
            if k not in ('H','U') and informative:
                assert abs(n10-old.ndcg)<1e-12
            table.append(dict(market=m,month=month,model=k,t2=t2,up2=up[:2].sum(),down2=down[:2].sum(),ndcg10=n10))
    return pd.DataFrame(table)


def bootstrap(table):
    diffs = {}
    for market in v.M:
        a = table[table.market==market].pivot(index='month',columns='model',values='t2')
        for ref in REFS:
            diffs[market,ref] = a.H-a[ref]
    arr = pd.DataFrame(diffs).reindex(v.CAL[-34:]).to_numpy()
    values = np.nan_to_num(arr)
    ones = np.isfinite(arr).astype(float)
    delta = values.sum(0)/ones.sum(0)
    omit3 = np.array([s.sort_values().iloc[:-3].mean() for s in diffs.values()])
    bands = []
    rng = np.random.default_rng(134)
    # Bootstrap via month multiplicities, not a resampled tensor of contrasts.
    for block in (6,3,12):
        n = len(arr)
        reps = []
        while sum(len(r) for r in reps)<12000:
            starts = rng.integers(0,n,(12000,(n+block-1)//block))
            ix = ((np.repeat(starts,block,axis=1)[:,:n]+np.arange(n)%block)%n)
            counts = np.zeros_like(ix,dtype=float)
            np.add.at(counts,(np.arange(len(ix))[:,None],ix),1)
            den = counts@ones
            keep = den.min(1)>0
            reps.append((counts@values)[keep]/den[keep])
        sample = np.vstack(reps)[:12000]
        sd = sample.std(0,ddof=1)
        active = sd>=1e-12
        q = np.percentile(np.max(np.abs(sample[:,active]-delta[active])/sd[active],axis=1),95.)
        lo = np.where(active,delta-q*sd,np.nan)
        hi = np.where(active,delta+q*sd,np.nan)
        test = np.column_stack((delta,omit3,lo,hi))
        for (m,r),row in zip(diffs,test):
            bands.append([m,r,block,*row])
    fields = ['market','ref','block','delta','omit3','lo','hi']
    return pd.DataFrame(bands,columns=fields).set_index(fields[:3],verify_integrity=True)


def compare(table):
    measures = table.groupby(['market','model']).agg(months=('t2','size'),t2=('t2','mean'),
            up2=('up2','sum'),down2=('down2','sum'),ndcg10=('ndcg10','mean'))
    given = v.read(ROOT/'out/summary.csv').query("sample=='main'").set_index(['market','model'])
    pd.testing.assert_frame_equal(measures.loc[given.index],given[measures.columns],check_dtype=False,atol=1e-12,rtol=0)
    print(measures.loc[(slice(None),['H','U','R','L07']),:].sort_index().round(7))
    refs = v.read(ROOT/'out/bands.csv').set_index(['market','ref','block'],verify_integrity=True)
    assert len(refs)==54
    replica = bootstrap(table)
    pd.testing.assert_frame_equal(replica.sort_index(),refs[replica.columns].sort_index(),
                                  check_dtype=False,atol=1e-12,rtol=0)
    print('ET134, 54 bands verified')
    print(refs.loc[(slice(None),['R','U','L07'],6),['delta','omit3','lo','hi']].round(7))
    for market in v.M:
        a = measures.loc[market]
        ok = [a.loc['H','months']>=24,a.loc['H','down2']<=a.loc['R','down2'],
              a.loc['H','up2']>=a.loc['R','up2'],a.loc['H','ndcg10']>=a.loc['R','ndcg10']]
        for ref in ('R','L07','U'):
            test = refs.xs((market,ref),level=('market','ref'))
            ok.extend([test.delta.min()>=.01,(test.lo>0).all(),test.omit3.min()>0])
        print(market, list(map(bool,ok)), 'fewer losses than U',a.loc['H','down2']<a.loc['U','down2'])


if __name__=='__main__':
    args = argparse.ArgumentParser()
    args.add_argument('--score',action='store_true')
    config = args.parse_args()
    z,log,days,y = reconstruct()
    verify_locked(z,log)
    if config.score:
        compare(monthly(z,days,y))
