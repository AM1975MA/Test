"""Verifica indipendente ET132 dalla cartella et/. Nessuna scrittura su disco."""
import argparse
import hashlib
import io
import itertools
import math
from pathlib import Path
import zipfile

import numpy as np
import pandas as pd

M = ('USA', 'EU', 'TR')
K = ['market', 'date']
METHODS = ['ORIG', 'VOL', 'ET90', 'L07']
PATH = Path('et132')
Q = Path('inputs/ETF/Perseo_Q_Ricerca_20261213.zip')
CAL = pd.period_range('2022-01', '2026-10', freq='M').astype(str).tolist()


def read(path):
    return pd.read_csv(path, float_precision='round_trip')


def check_sources():
    manifest = Path('et131/inputs.sha256').read_bytes()
    assert hashlib.sha256(manifest).hexdigest() == '2477adba080d826ab5f71794d00d1fba1b753207b65f455953d76bb911290445'
    paths = []
    for line in manifest.decode().splitlines():
        dig, path = line.split('  ')
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest() == dig, path
        paths.append(path)
    assert len(set(paths)) == len(paths) == 60

    def files(prefix):
        return sorted(x for x in paths if x.startswith(prefix))

    def stack(prefix):
        return pd.concat(map(read, files('et119/out/' + prefix)), ignore_index=True)

    f, y = stack('forecast_'), stack('outcome_')
    key = K + ['ticker']
    assert len(f) == 120814 and f[key].equals(y[key]) and not f.duplicated(key).any()
    f.index.name = 'row'
    eligible = f.ok & f.rep
    assert eligible.sum() == 58030
    for field in ('position', 'family_id'):
        assert not f[eligible].duplicated(K + [field]).any()
    b = np.vstack([np.load(x, allow_pickle=False) for x in files('et122/out/pred')])
    assert len(b) == f.ok.sum()
    f.loc[f.ok, ['lv', 'N']] = b[:, [0, 3]]
    f['A'] = f.p + f.down
    u = f[f.ok]
    assert np.isfinite(u[['lv', 'N', 'A', 'p', 'sign']]).all().all()
    np.testing.assert_allclose(u.sign * u.A, u.p, atol=1e-12, rtol=0)
    choices = read('et130/lock/scelte.csv').query("layer=='L07'").fillna({'last': ''})
    assert len(choices) == 174 and not choices.duplicated(K).any()
    assert (choices['last'] < choices.cut).all()
    with zipfile.ZipFile(Q) as z:
        plans = read(z.open('strategia/risultati/regole_piani.csv')).dropna(subset=['a']).sort_values('date')
    plans = plans[plans.date >= '2022-01'].drop_duplicates(['market', 'date'])
    plans = plans.loc[~plans.assign(month=plans.date.str[:7]).duplicated(['market', 'month'])].copy()
    plans['next'] = plans.groupby('market').date.shift(-1).fillna('')
    days = y[K + ['complete','end']].drop_duplicates().merge(plans[K + ['known','next']], validate='1:1')
    days = days.merge(choices, validate='1:1')
    assert len(days) == 174 and days.complete.sum() == 170
    assert (days.known < days.date).all() and (days.end.fillna('') == days['next']).all()
    assert days.cut.tolist() == pd.to_datetime(days.date).dt.to_period('Q').dt.start_time.dt.strftime('%Y-%m-%d').tolist()
    assert (days.groupby(['market','cut'])[['selected','train','last']].nunique() == 1).all().all()
    for market in M:
        assert sorted(days.date[days.market == market].str[:7]) == CAL
    for file in ('et119/out/predictive_months.csv','et130/out/modelli.csv'):
        dig = hashlib.sha256(Path(file).read_bytes()).hexdigest()
        assert dig+'  '+file in (PATH/'inputs.sha256').read_text().splitlines()
    return f, y, days.set_index(K)


def prices(market):
    with zipfile.ZipFile(Q) as z:
        with np.load(io.BytesIO(z.read('inputs/Perseo_F29/frozen/corrette/' + market + '.npz'))) as data:
            idx = pd.DatetimeIndex(data['dates']).strftime('%Y-%m-%d')
            frames = {col: pd.DataFrame(data[col], index=idx, columns=data['names'])
                      for col in ('open', 'close', 'volume')}
        if market != 'USA':
            corrections = read(z.open('prova/data/d_variazioni.csv'))
            if market == 'TR':
                corrections = pd.concat([corrections, read(z.open('prova/data/d_ottobre_locale.csv'))])
            corr = corrections.query("market==@market and uso=='scambi'")
            assert len(corr) == {'TR':91,'EU':21}[market]
            for r in corr.itertuples():
                assert pd.isna(frames['close'].at[r.day,r.ticker])
                for name, frame in frames.items():
                    frame.at[r.day, r.ticker] = getattr(r, name)
    return frames


def verify_prices(f, y, days):
    late = []
    for market in M:
        bars = prices(market)
        for date, g in f[f.market == market].groupby('date'):
            day = days.loc[(market, date)]
            close = bars['close'].loc[:date, g.ticker].iloc[-65:-1]
            assert len(close) == 64 and close.index[-1] < date
            if close.index[-1] > day.known:
                late.append((market,date[:7]))
            returns = np.log(close.where(close > 0)).diff().iloc[1:]
            reps = returns.loc[:, g.loc[g.rep, 'ticker']]
            median = reps.median(axis=1).where(reps.count(axis=1) >= 10)
            rel = returns.loc[:, g.loc[g.ok,'ticker']].sub(median, axis=0)
            assert rel.count().min() >= 42 and rel.tail(21).count().min() >= 14
            np.testing.assert_allclose(rel.std().clip(lower=1e-6), np.exp(g.lv[g.ok]), rtol=1e-10, atol=1e-12)
            if day.complete:
                op, vol = (bars[k].loc[[date,day.end],g.ticker] for k in ('open','volume'))
                ok = ((op > 0) & (vol > 0) & np.isfinite(op) & np.isfinite(vol)).all()
                ret = (op.iloc[1] / op.iloc[0] - 1).where(ok)
                excess = ret - ret.loc[g.ticker[g.rep]].median()
                for key, values in [('valid',ok), ('up',excess >= .05), ('dn',excess <= -.05)]:
                    np.testing.assert_array_equal(values.to_numpy(), y.loc[g.index,key].to_numpy())

    return late

def forecasts(f, days):
    for (m,d), g in f[f.ok & f.rep].groupby(K):
        choice = days.loc[(m,d),'selected']
        raw = pd.DataFrame(dict(ET90=g.p, vol=g.lv, AN=g.A*g.N, ORIG=-g.position))
        r = raw.rank(method='average')
        s = r[['ORIG','vol','ET90']].rename(columns={'vol':'VOL'})
        s['L07'] = r[choice.split('+')].mean(axis=1)
        # Stable sort on the original positions resolves ties only for lists.
        order = s.loc[g.position.sort_values().index].rank(ascending=False,method='first').astype(int).loc[s.index]
        yield m,d,g,s,order,r


def auc_ap(score, hit):
    tab = hit.astype(int).groupby(score).agg(['sum','size']).sort_index(ascending=False)
    pos = tab['sum'].to_numpy()
    neg = tab['size'].to_numpy() - pos
    assert 0 < pos.sum() < len(hit) and tab['size'].sum() == len(hit)
    auc = (pos @ (neg.sum() - neg.cumsum() + .5*neg)) / (pos.sum() * neg.sum())
    ap = pos @ (pos.cumsum() / tab['size'].cumsum().to_numpy()) / pos.sum()
    return auc, ap


def et130(f, y, days):
    base = read('et130/out/diagnosi.csv').query("item=='auc_orig'").set_index(['market','month'])
    assert len(base) == 95 and base.index.is_unique
    ref130 = read('et130/out/modelli.csv').query("layer=='L07'").set_index(['market','month'])
    ref119 = read('et119/out/predictive_months.csv').query("universe=='rep'").set_index(['market','month'])
    checked = []
    for m,d,g,s,order,r in forecasts(f,days):
        ix = (m,d[:7])
        if ix not in base.index:
            continue
        t = y.loc[g.index]
        hit = t.up[t.valid]
        ref = base.loc[ix]
        assert ref.n == len(hit)
        a = [auc_ap(s.loc[hit.index,k],hit)[0] for k in ['ET90','L07','ORIG','VOL']]
        np.testing.assert_allclose(a[:3],ref[['ref','new','simple']].astype(float),atol=1e-14,rtol=0)
        x, z = ref130.loc[ix], ref119.loc[ix]
        assert len(hit) == x.n == z.n
        np.testing.assert_allclose(a,[x.ref,x.new,z.auc_orig,x.simple],atol=1e-14,rtol=0)
        checked.append(ix)
    assert sorted(checked) == sorted(base.index)
    print('ET130 OK · 60 hash, 174 piani e volatilità, 170 scadenze, 95 × 4 AUC')


def orders(f, days):
    lock = read(PATH / 'lock/orders.csv.gz').set_index('row')
    order = pd.concat([o for _,_,_,_,o,_ in forecasts(f,days)])
    assert lock.index.is_unique
    pd.testing.assert_frame_equal(lock[METHODS].sort_index(), order.sort_index(), check_dtype=False, check_exact=True)
    print('ET132 OK ·', len(order), 'righe × 4 posizioni')


def select(r, hit, past, day):
    # Reconstruct the ten ET130 candidates and the sequence of matured decisions.
    training = [item for date,item in past if date < day.cut]
    assert len(training) == day.train
    assert max([date for date,item in past if date < day.cut],default='') == day['last']
    if len(training) >= 12:
        means = pd.DataFrame(training).mean()
        assert day.selected == means.index[means >= means.max()-1e-14][0]
    else:
        assert day.selected == 'ET90'
    if day.complete and 0 < hit.sum() < len(hit):
        for a,b in itertools.combinations(r.columns,2):
            r[a+'+'+b] = (r[a]+r[b])/2
        w = r.loc[hit.index].rank()
        p = hit.sum()
        auc = (w[hit].sum() - p*(p+1)/2) / (p*(len(hit)-p))
        past.append((day.end,auc))


def measures(f,y,days,extra=None):
    rows,flows = [],[]
    past = {m:[] for m in M}
    discounts = [1/math.log2(i+1) for i in range(1,11)]
    for m,d,g,s,order,r in forecasts(f,days):
        day = days.loc[(m,d)]
        t = y.loc[g.index]
        obs = t[t.valid]
        select(r,obs.up,past[m],day)
        if not day.complete:
            continue
        if extra is not None:
            order = order.join(extra.loc[g.index])
            s = s.join(-extra.loc[g.index])
        count = int(obs.up.sum())
        info = 0 < count < len(obs)
        complete10 = len(g)>=10 and t.valid[(order<=10).any(axis=1)].all()
        upside, downside = obs.index[obs.up],obs.index[obs.dn]
        a,b = np.meshgrid(upside,downside,indexing='ij')
        a,b = a.ravel(),b.ravel()
        mask = np.abs(f.lv[a].to_numpy()-f.lv[b].to_numpy()) <= math.log(1.05)
        mask &= np.abs(f.A[a].to_numpy()-f.A[b].to_numpy()) <= .01
        # Each representative is from a distinct family, verified above.
        u,v = a[mask],b[mask]
        if complete10 and info and d >= '2024':
            for label,idx in [('up',upside),('down',downside)]:
                x = order.loc[idx,['ET90','L07']]
                levels = (x > 2).astype(int) + (x > 10).astype(int)
                item = dict(market=m,event=label,model='L07',ref='ET90')
                for i,j in itertools.product(range(3),repeat=2):
                    item[f'n{i}{j}'] = ((levels.ET90==i) & (levels.L07==j)).sum()
                flows.append(item)
        for k in order.columns:
            z = order[k].sort_values().index[:10]
            top = order.ET90.sort_values().index[:10]
            gain = sum(weight for i,weight in zip(z,discounts) if i in upside)
            item = dict(market=m,month=d[:7],model=k,main=info and complete10,informative=info,full=complete10,
                        n=len(obs),miss=10-len(z.intersection(obs.index)),same_order=order[k].equals(order.ET90),
                        same10=set(z)==set(top),same_head=z.equals(top),
                        ndcg=gain/sum(discounts[:count]) if count else np.nan, pairs=len(u))
            if info:
                item['auc'],item['ap'] = auc_ap(s.loc[obs.index,k],obs.up)
                assert 0 <= item['ndcg'] <= 1
            if len(u):
                diff = s.loc[u,k].to_numpy() - s.loc[v,k].to_numpy()
                item['pair'] = ((diff > 0) + .5*(diff == 0)).mean()
            for n in (2,5,10):
                for name,ids in [('up',upside),('down',downside)]:
                    item[name+str(n)] = len(z[:n].intersection(ids))
                item['net'+str(n)] = (item['up'+str(n)]-item['down'+str(n)])/n
            rows.append(item)
    return pd.DataFrame(rows),pd.DataFrame(flows).groupby(['market','model','ref','event'],as_index=False).sum()


def inference(panel,seed=132,methods=None):
    if methods is None:
        methods = [('L07','ET90'),('L07','VOL'),('L07','ORIG'),('ET90','VOL'),('ET90','ORIG')]
    series = {}
    for market in M:
        sub = panel[panel.market==market].pivot(index='month',columns='model',values='ndcg')
        for k,h in methods:
            series[(market,k,h)] = sub[k] - sub[h]
    data = pd.DataFrame(series,index=CAL[-34:])
    rng = np.random.default_rng(seed)
    B,n = 12000,len(data)
    rows = []
    means = data.mean().to_numpy()
    for block in (6,3,12):
        # Represent each circular resample by its calendar month multiplicities.
        starts = rng.integers(0,n,(B,math.ceil(n/block)))
        freq = np.zeros((B,n))
        for t in range(n):
            freq[np.arange(B),(starts[:,t//block]+t%block)%n] += 1
        den = freq @ data.notna().to_numpy(dtype=float)
        assert np.min(den)>0
        boot = (freq @ data.fillna(0).to_numpy())/den
        sd = np.std(boot,axis=0,ddof=1)
        keep = sd >= 1e-12
        z = np.abs(boot[:,keep]-means[keep])/sd[keep]
        radius = np.percentile(z.max(axis=1),95)*sd
        for j,(m,k,h) in enumerate(data):
            d = data[m,k,h].dropna()
            pair = panel[panel.market==m].groupby('model').down10.sum()
            rows.append(dict(se=sd[j],critical=np.percentile(z.max(axis=1),95),constant=not keep[j],
                             wins=(d>1e-12).sum(),losses=(d< -1e-12).sum(),extra_down=pair[k]-pair[h],market=m,model=k,ref=h,months=len(d),block=block,delta=d.mean(),
                             omit3=d.sort_values().iloc[:-3].mean(),lo=means[j]-radius[j] if keep[j] else np.nan,
                             hi=means[j]+radius[j] if keep[j] else np.nan))
    return pd.DataFrame(rows)


def compare(frame,name,key,folder=PATH):
    a = frame.set_index(key,verify_integrity=True).sort_index()
    b = read(folder / 'out' / (name+'.csv')).set_index(key,verify_integrity=True).sort_index()
    pd.testing.assert_frame_equal(a,b[a.columns],check_dtype=False,check_exact=False,atol=1e-12,rtol=0)
    print(name,len(a),'righe verificate')


def evaluate(f,y,days,late):
    z,flows = measures(f,y,days)
    main = z[z.main & (z.month >= '2024')]
    compare(z,'monthly',['market','month','model'])
    compare(flows,'flows',['market','model','ref','event'])
    print(main.groupby(['market','model']).ndcg.agg(['mean','size']))
    bands = inference(main)
    compare(bands,'bands',['market','model','ref','block'])
    print(bands[bands.block == 6].to_string(index=False))
    eu = main[main.market=='EU'].pivot(index='month',columns='model',values='ndcg')
    eu = eu.drop(index=[d for m,d in late if m=='EU'],errors='ignore')
    print(late,'EU sensibilità',len(eu),eu.mean(),eu.L07.mean()-eu.mean())
    return z,bands


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--orders',action='store_true')
    parser.add_argument('--score',action='store_true')
    args = parser.parse_args()
    if not __debug__:
        raise RuntimeError('Eseguire senza -O')
    f, y, days = check_sources()
    late = verify_prices(f,y,days)
    et130(f,y,days)
    if args.orders or args.score:
        orders(f,days)
    if args.score:
        evaluate(f,y,days,late)
