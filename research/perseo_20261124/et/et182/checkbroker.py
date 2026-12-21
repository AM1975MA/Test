"""Solo parità su conti ET180 esistenti: python -B et182/checkbroker.py."""
import hashlib
from pathlib import Path
import sys
from time import perf_counter
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))


def no_output(path, *args, **kwargs):
    # core crea questa cartella già all'importazione.
    if path != ROOT / 'et28' / 'out':
        raise PermissionError(path)


with patch.object(Path, 'mkdir', no_output):
    from et180 import strategie as S
from et182.broker import Broker
import numpy as np
import pandas as pd

EXTRA = ('E0013', 'E0414')
DIRECT = ('U0000', 'E0000', 'F7', *EXTRA, 'E4444', 'ECAP')
FILES = ('eseguiti_00.csv.gz', 'eseguiti_01.csv.gz', 'eseguiti_stress.csv.gz')


def verify_inputs():
    S.check()
    S.check('congelato.sha256')
    for folder, manifest, selected in [
        (ROOT/'et12', 'SHA256SUMS',
         lambda s: s.startswith(('code/', 'dati/D2/', 'results/D2_')) or s == 'dati/piani.csv'),
        (S.HOME, 'risultati.sha256',
         lambda s: s in (*FILES, 'nav.csv.gz', 'sintesi.csv') or s in
         [f'ordini_{m}.csv.gz' for m in S.MARK]),
    ]:
        for line in (folder/manifest).read_text().splitlines():
            digest, name = line.split(maxsplit=1)
            if selected(name):
                with (folder/name).open('rb') as f:
                    assert hashlib.file_digest(f, 'sha256').hexdigest() == digest, name


def read(name, **kwargs):
    return pd.read_csv(S.HOME/name, float_precision='round_trip', **kwargs)


def compare_core(m, rule, sc, t, d, result, errors):
    # simulate non esporta risk_trace, perciò intercettiamo il suo libro originale.
    engine = S.C.engine
    trace = []

    def record(*args, **kw):
        book = engine(*args, **kw)
        trace.append(book['risk_trace'])
        return book

    with patch.object(S.C, 'engine', record):
        x = S.sim(m, rule, sc, t, d)
    D = len(x.nav)
    fills = result['fills']

    def check(field, a, b, atol=1e-7):
        np.testing.assert_allclose(a, b, rtol=0, atol=atol, err_msg=str((m, rule, sc, field)))
        errors[field] = max(errors.get(field, 0.), float(np.max(np.abs(np.asarray(a)-b))))

    check('nav', result['nav'], x.nav)
    check('fees', result['fees'], np.bincount(x.i, x.fee, minlength=D), 1e-9)
    check('turnover', result['turnover'], np.bincount(x.i, abs(x.v)/x.nav[x.i], minlength=D), 1e-12)
    check('exposure', result['exposure'], x.l[:, 12], 1e-12)
    np.testing.assert_array_equal(result['orders'], np.bincount(x.i, minlength=D))
    np.testing.assert_array_equal(result['stops'], x.l[:, 8])
    np.testing.assert_array_equal(result['reentry'], trace[0][:, 5])
    assert [(f.day, f.ticker, f.kind) for f in fills] == [
        (a['index'], a['ticker'], a['kind']) for a in x.tr]
    check('price', [f.price for f in fills], x.px, 1e-12)
    check('quantity', [f.quantity for f in fills], x.v/x.px)
    check('notional', [f.quantity*f.price for f in fills], x.v)
    check('fee', [f.cost for f in fills], x.fee, 1e-9)


def check_market(m, extra, archive_nav, summary, matrices):
    z = S.dati(m)
    u, start = z.u, z.u.c.start
    q = u.c.q
    b = Broker(q, u.c.bm)
    # Se presente, proietta lo stesso piano sulla griglia estesa. Non ricalcola
    # né segnali né coppie. Le distanze fisse usano una vista a stride zero.
    path = ROOT/'tmp'/f'prices_{m}.npz'
    wide = None
    if path.exists():
        with np.load(path) as prices:
            wide = Broker(prices, u.c.bm)
            mapping = pd.Index(prices['tickers']).get_indexer(q['tickers'])
            assert (mapping >= 0).all()
            np.testing.assert_array_equal(prices['dates'], q['dates'])
            wide_ids = mapping[u.ids]
            wide_dist = prices['dist']
            wide_fixed = np.broadcast_to(.055, wide.shape)
    orders = read(f'ordini_{m}.csv.gz', parse_dates=['date'])
    orders = pd.concat([orders, extra[extra.market == m]], ignore_index=True)
    by_rule = orders.groupby(['rule', 'scenario'], sort=False)
    nav = archive_nav[archive_nav.market == m]
    np.testing.assert_array_equal(z.days[start:], nav.date)
    cases = trades = direct = 0
    elapsed = wide_elapsed = 0.
    errors = {}
    for rule in dict.fromkeys((*DIRECT, *S.GRID)):
        t, d = S.nastro(m, rule)
        if rule in S.GRID:
            for field, a in [('weights', t), ('stop', d)]:
                assert hashlib.sha256(a.tobytes()).hexdigest() == matrices.loc[(m, rule), field]
        ids = u.ids
        ix = (np.arange(u.n)[:, None], ids)
        w = t[ix]
        np.testing.assert_allclose(np.where(ids < u.cash, w, 0.).sum(1),
                                   t[:, :u.cash].sum(1), atol=1e-14, rtol=0.)
        compact = d[ix]
        g = u.b['g7'][:u.n] if rule == 'F7' else q['g']
        for sc in S.SC:
            key = (m, rule, sc)
            ref = by_rule.get_group((rule, sc))
            result = b.run(ids, w, d, g, sc, details=True)
            begin = perf_counter()
            other = b.run(ids, w, compact, g, sc, events=q['events'])
            elapsed += perf_counter()-begin
            for name in other:
                np.testing.assert_array_equal(other[name], result[name], err_msg=str((*key, name)))
            if wide is not None:
                full = wide_dist if d is z.dist else wide_fixed
                begin = perf_counter()
                projected = wide.run(wide_ids, w, full, g, sc)
                wide_elapsed += perf_counter()-begin
                for name in projected:
                    np.testing.assert_allclose(projected[name], result[name], rtol=0,
                                               atol=1e-7 if name == 'nav' else 1e-10,
                                               err_msg=str((*key, name, 'griglia estesa')))
            if rule in DIRECT:
                compare_core(m, rule, sc, t, d, result, errors)
                direct += 1
            fills = [f for f in result['fills'] if f.day >= start]
            assert len(fills) == len(ref), key
            assert [(z.days[f.day], f.ticker, f.kind) for f in fills] == list(
                zip(ref.date, ref.ticker, ref.kind)), key
            for field, values, tol in [('notional', [f.price*f.quantity for f in fills], 1e-7),
                                       ('fee', [f.cost for f in fills], 1e-9)]:
                err = np.max(np.abs(values-ref[field].values))
                assert err <= tol, (key, field, err)
                errors['file_'+field] = max(errors.get('file_'+field, 0.), err)
            if rule in nav.columns:
                if sc == 'base':
                    err = np.max(abs(result['nav'][start:]-nav[rule].values))
                    assert err <= 1e-7, (key, err)
                    errors['file_nav'] = max(errors.get('file_nav', 0.), err)
                row = summary.loc[key]
                for field in ('orders', 'stops', 'fees'):
                    assert abs(result[field][start:].sum()-row[field]) < 1e-7, (key, field)
                assert abs(result['exposure'][start:-1].mean()-row.exposure) < 1e-12, key
                assert abs(result['nav'][-1]-row.nav1) < 1e-7, key
            cases += 1
            trades += len(fills)
    timing = f'run compatto {elapsed*1e6/cases:.0f} µs'
    if wide is not None:
        timing += f', {wide.shape[1]} colonne {wide_elapsed*1e6/cases:.0f} µs'
    print(f'{m} OK | ET28 {direct} | archivi ET180 {cases} conti, {trades} eseguiti | '
          f'{timing} | errori massimi ' +
          ' '.join(f'{k}={v:.3g}' for k, v in errors.items()), flush=True)


def main():
    if not __debug__:
        raise RuntimeError('Usare Python senza -O')
    verify_inputs()
    extra = pd.concat([read(name).query('rule in @EXTRA') for name in FILES])
    extra['date'] = pd.to_datetime(extra.date.astype(str), format='%Y%m%d')
    nav = read('nav.csv.gz', parse_dates=['date'])
    summary = read('sintesi.csv').query("period == 'tot'").set_index(['market', 'rule', 'scenario'])
    matrices = read('matrici.csv').set_index(['market', 'rule'])
    for m in S.MARK:
        check_market(m, extra, nav, summary, matrices)


if __name__ == '__main__':
    main()
