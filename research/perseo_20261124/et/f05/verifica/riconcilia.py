"""Verifica indipendente dei conti F05. Argomenti radice conti F03, tmp04, run F05, destinazione e area."""
import sys
import math
from pathlib import Path
from contextlib import ExitStack

import numpy as np
import pandas as pd

assert __debug__
W, F, I, O = map(Path, sys.argv[1:5])
area = sys.argv[5]
assert area in ('TR', 'USA', 'EU')
paired = '--coppie' in sys.argv
assert not (paired and '--sens' in sys.argv)
O.mkdir(parents=True, exist_ok=True)

def leggi_serie():
    """Barre, date, mediana alla vigilia e prezzi di valorizzazione senza importare il simulatore."""
    with np.load(W/f'rebuild/senza/grid_{area}d2.npz') as z:
        dates = z['dates']
        symbols = z['tickers'][:-2]
        original = z['dist'][:, :-2]
    if area == 'TR':
        with np.load(W/'conto_TR/assi.npz') as z:
            np.testing.assert_array_equal(z['dates'], dates)
            np.testing.assert_array_equal(z['names'], symbols)
        with np.load(W/'conto_TR/barre.npz') as z:
            op, low, high, close, vol, div, split, observed = z['raw'].transpose(2, 0, 1)
            assert np.all((split == 1) | np.isnan(split))
            pc = z['pc']
            good = (observed == 1) & (vol > 0) & (low > 0) & (high >= low) & (close > 0) & (op > 0) & (op <= high + 1.e-6) & (op >= low - 1.e-6)
            med = pd.DataFrame(np.where(good, vol, 0.)).shift().rolling(20).median().values
            np.testing.assert_allclose(med[20:], z['med'][20:])
            previous = pd.DataFrame(np.where(good, close, np.nan)).ffill().shift().values
            mark = pd.DataFrame(np.where((op > 0) & (pc > 0), op, np.nan)).ffill().fillna(1.).values
            div = np.nan_to_num(div)
    else:
        with np.load(W/f'D2/inputs/Perseo_F29/frozen/corrette/{area}.npz') as z:
            np.testing.assert_array_equal(z['names'], symbols)
            h = z['dates'].searchsorted(dates)
            np.testing.assert_array_equal(z['dates'][h], dates)
            assert h[0] >= 20 and np.all(np.diff(h) == 1)
            op, low, high, close, vol = (z[k][h] for k in ('open', 'low', 'high', 'close', 'volume'))
            good = (op > 0) & (low > 0) & (high >= low) & (close > 0) & (vol > 0)
            med = pd.DataFrame(z['volume']).fillna(0.).shift().rolling(20).median().values[h]
            previous = pd.DataFrame(z['close']).ffill().shift().values[h]
            pc = np.nan_to_num(previous, nan=1.)
            mark = np.where(np.isnan(op), pc, op)
            div = np.zeros_like(op)
        with np.load(W/f'rebuild/senza/grid_{area}d2.npz') as z:
            np.testing.assert_array_equal(pc, z['PC'][:, :-2])
            np.testing.assert_array_equal(mark, z['O'][:, :-2])
    return dates, op, low, vol, div, good, med, previous, pc, mark, original

dates, op, low, vol, div, good, med, previous, pc, mark, original = leggi_serie()
n, cols = op.shape
assert n == len(dates)
months = np.flatnonzero(~pd.DatetimeIndex(dates).to_period('M').duplicated())
assert len(months) == 83 and int(months[-1]) == n - 1
assert str(dates[months[48]])[:7] == '2024-01'

def verifica(row, y, a, dist, prev, detail=None):
    sens = getattr(row, 'prova', '')
    fee_fixed = 2. if sens in ('fisso2','stop_fisso2') else 1.
    initial_cash = {'saldo5':5000., 'saldo20':20000.}.get(sens, 10000.)
    ceiling = {'limite1':1.01, 'limite3':1.03}.get(sens, 1.02)
    start = 0 if row.periodo == 'lungo' else months[48]
    lag = int(row.scenario[1])
    assert row.periodo in ('lungo', 'breve', 'ponte')
    assert row.scenario in ('c0', 'c1', 'c2', 's1', 's2')
    assert row.metodo in ('B', 'P', 'R', 'M', 'C', 'V', 'G', 'S', 'PM', 'PR', 'RM')
    assert row.metodo != 'V' or row.periodo == 'ponte'
    part, rate, slip = (.10, .0015, .001) if row.scenario[0] == 'c' else (.01, .003, .005)
    if sens=='lato30': rate = .003
    assert len(y) == n - start and y[0] == initial_cash and (y > 0).all()
    assert len(a) == row.ordini and a['stop'].sum() == row.stop
    assert np.isin(a['stop'], [0, 1]).all()
    t, j = a['day'].astype(int), a['id'].astype(int)
    q, px, fee, stop = a['qty'], a['price'], a['fee'], a['stop'] == 1
    assert (np.diff(t) >= 0).all() and (t >= start+lag).all() and (t < n-1).all()
    assert ((j >= 0) & (j < cols)).all() and ((q != 0) & (q == np.floor(q))).all()
    p, p0, p1 = op[t, j], pc[t, j], previous[t, j]
    assert np.all((p > 0) & (p0 > 0) & (px > 0))
    assert np.all(np.abs(fee - fee_fixed - np.abs(q * px) * rate) < 1.e-8)
    assert abs(fee.sum() - row.costi) < 1.e-6
    buy = q > 0
    assert not np.any(stop & buy)
    delay = (~stop) & (np.abs(p - px) >= 1.e-8)
    assert not (delay & buy).any()
    assert (np.abs(px[delay] - p[delay] * (1.-slip)) < 1.e-8).all()
    if row.metodo == 'S' or sens in ('stop_dopo','stop_fisso2'):
        assert not stop.any()
    # La barriera variabile può essere sostituita da quella fissa nel selettore.
    ts, js = t[stop], j[stop]
    def plausibile(d):
        barrier = p0[stop] * (1.-d)
        hit = (p[stop] <= barrier) | ((low[ts, js] > 0) & (low[ts, js] <= barrier))
        fill = np.minimum(p[stop], barrier) * (1.-slip)
        return hit & (np.abs(fill - px[stop]) < 1.e-8)
    levels = original if row.periodo == 'ponte' else dist
    candidates = plausibile(levels[ts-lag, js])
    if row.ramo in ['LIB', 'GRA', 'L', 'A']:
        candidates |= plausibile(.055)
    assert candidates.all(), (row.chiave, ts[~candidates][:5])
    # Somme assolute sullo stesso ETF nello stesso giorno, stop inclusi.
    ticket = cols*t+j
    code, inv = np.unique(ticket, return_inverse=True)
    t0, j0 = np.divmod(code, cols)
    gross = np.bincount(inv.ravel(), weights=np.abs(q))
    assert (gross <= np.floor(part*vol[t0, j0])).all()
    assert (gross <= np.floor(part*med[t0, j0])).all()
    same = np.isin(ticket[stop], ticket[buy])
    # Disponibilità prima delle vendite, senza spendere dividendi maturati.
    flow = q*px + fee
    available = initial_cash-np.r_[0., np.bincount(t, weights=flow, minlength=n).cumsum()[:-1]]
    assert (initial_cash-flow.cumsum() >= -1.e-6).all()
    margin = np.nan
    if row.metodo != 'V':
        assert (px[buy] <= p0[buy]*ceiling + 1.e-8).all()
        reserve = np.bincount(t[buy], weights=fee_fixed+q[buy]*p0[buy]*ceiling*(1.+rate), minlength=n)
        margin = np.min(available[reserve > 0] - reserve[reserve > 0], initial=initial_cash)
        assert margin >= -1.e-6
    # Raggruppare per titolo in ordine cronologico stabile. Ogni saldo di quote
    # resta in vigore dall'apertura seguente fino alla nuova operazione inclusa.
    order = np.argsort(j, kind='stable')
    ids, days = j[order], t[order]
    amount = np.cumsum(q[order])
    change = np.r_[True, ids[1:] != ids[:-1]]
    ends = np.r_[np.where(change)[0][1:], len(order)]
    qty = amount - np.repeat(np.r_[0., amount[ends[:-1]-1]], np.diff(np.r_[0, ends]))
    assert (qty >= 0).all()
    initial = np.empty_like(qty)
    initial[order] = qty-q[order]
    new_asset = np.isin(ticket[stop], ticket[buy & (initial == 0)])
    triggered_open = np.abs(px[stop] - p[stop]*(1.-slip)) < 1.e-8
    assert np.all(~new_asset | same)
    last = np.r_[days[1:], n-1]
    last[ends-1] = n-1
    length = np.where(qty > 0, last-days, 0)
    item = np.repeat(np.arange(len(order)), length)
    d = np.arange(len(item)) + (days+1-length.cumsum()+length)[item]
    ix = ids[item]
    active = qty[item]
    # Posizioni ancora aperte dopo tutti i movimenti su una barra senza minimo
    # ma con volume e apertura. Una riga di esposizione vale una seduta-titolo.
    missing_low = (op[d-1, ix] > 0) & (vol[d-1, ix] > 0) & ~(low[d-1, ix] > 0)
    missing_open = ~(op[d, ix] > 0)
    assets = np.bincount(d, weights=active*mark[d, ix], minlength=n)
    accrued = np.bincount(d, weights=active*div[d, ix], minlength=n).cumsum()
    reconstructed = (available + accrued + assets)[start:]
    err = np.abs(reconstructed - y).max()
    assert err < 1.e-6, (row.chiave, err)
    dd = 100.*(reconstructed / np.maximum.accumulate(reconstructed) - 1.).min()
    years = (dates[-1]-dates[start]) / np.timedelta64(1, 'D') / 365.2425
    cagr = 100.*math.expm1(math.log(reconstructed[-1]/initial_cash) / years)
    returns = np.diff(reconstructed) / reconstructed[:-1]
    downside = np.sqrt(np.mean(np.minimum(returns, 0.)**2))
    assert max(abs(cagr-row.CAGR), abs(dd-row.MaxDD), abs(reconstructed[-1]-row.finale)) < 1.e-6
    if hasattr(row, 'dal2024'):
        assert str(dates[start])[:10] == row.inizio and str(dates[-1])[:10] == row.fine
        assert row.iniziale == initial_cash
        for first, last_, value, annual in [(months[48], n-1, row.dal2024, True),
                                            (start, months[72], row.fino2025, True),
                                            (months[72], n-1, row.nel2026, False),
                                            (start, n-1, row.totale, False)]:
            duration = (dates[last_]-dates[first]) / np.timedelta64(1, 'D') / 365.2425 if annual else 1.
            ratio = reconstructed[last_-start]/reconstructed[first-start]
            assert abs(100.*math.expm1(math.log(ratio) / duration)-value) < 1.e-6
    if hasattr(row, 'Sortino') and downside > 0:
        assert abs(returns.mean()*np.sqrt(252.)/downside-row.Sortino) < 1.e-6
    if hasattr(row, 'Calmar') and dd < 0:
        assert abs(cagr/(-dd)-row.Calmar) < 1.e-6
    exact = int(not sens and row.periodo == 'lungo' and row.metodo == 'B' and lag in (1, 2) and row.ramo in ('H', 'BP'))
    if exact:
        label = 'cap_rit' if row.scenario[0]=='c' else 'vol1'
        old = f'{row.gruppo}_{label}_prenotata_{row.ramo}'
        assert np.array_equal(prev[lag, 'nav'][old], y)
        assert np.array_equal(prev[lag, 'ordini'][old], a)
    if sens:
        assert row.iniziale == initial_cash
        assert abs(100.*np.mean(assets[start:]/reconstructed)-row.esposizione) < 1.e-6
        names = np.unique(j)
        gains = np.bincount(ix, weights=active*div[d, ix], minlength=cols)
        final = d == n-1
        gains += np.bincount(ix[final], weights=active[final]*mark[d[final], ix[final]], minlength=cols)
        gains -= np.bincount(j, weights=flow, minlength=cols)
        vector = np.sort(gains[names])
        assert len(names)==row.strumenti and abs(vector.sum()-row.utile)<1.e-6
        assert abs(vector[-3:].sum()-row.primi3)<1.e-6 and abs(vector[-1]-row.primo)<1.e-6
        if sens=='standard':
            subset=detail.loc[(row.periodo, row.ramo, row.metodo)]
            assert set(names)==set(subset.index)
            assert np.max(np.abs(gains[names]-subset.loc[names,'utile'].values))<1.e-6
    return dict(area=area, periodo=row.periodo, universo='catalogo' if row.gruppo=='FULL' else 'meta',
                scenario=row.scenario, metodo=row.metodo, conti=1, confronti_F04=exact,
                sedute=len(y), ordini=len(a), stop=int(stop.sum()), stop_dopo_acquisto=int(same.sum()),
                stop_dopo_nuova_posizione=int(new_asset.sum()), stop_su_acquisto_gia_in_gap=int((same & triggered_open).sum()),
                stop_su_nuova_posizione_gia_in_gap=int((new_asset & triggered_open).sum()),
                uscite_differite=int(delay.sum()), errore_saldo=err, margine_eseguiti=margin,
                prezzo_precedente_mancante=int((~np.isfinite(p1)).sum()),
                prezzo_precedente_diverso=int((np.isfinite(p1) & ~np.isclose(p1, p0, rtol=1.e-7)).sum()),
                operazioni_barra_incompleta=int((~good[t, j]).sum()),
                operazioni_senza_minimo=int((~(low[t, j] > 0)).sum()),
                posizioni_senza_minimo=int(missing_low.sum()), posizioni_senza_apertura=int(missing_open.sum()))


def sensibilita():
    cases=pd.read_csv(I/f'{area}_stress.csv')
    detail=pd.read_csv(I/f'{area}_titoli.csv').set_index(['periodo','ramo','metodo','id']).sort_index()
    assert detail.index.is_unique and (detail.area==area).all()
    assert len(cases)==116 and (cases.area==area).all()
    cases['chiave']=cases.periodo+'_'+cases.ramo+'_'+cases.prova+'_'+cases.metodo
    assert cases.chiave.is_unique
    cases['scenario']='c1'
    cases['gruppo']='FULL'
    cases['ordini']=cases.movimenti
    cases['costi']=cases.commissioni
    records=[]
    with ExitStack() as stack:
        with np.load(W/'W31/privato/distanze/FULL_I.npz') as z: dist=z[area]
        nav, trades = [stack.enter_context(np.load(I/f'{area}_sens{k}.npz')) for k in ('nav', 'ordini')]
        np.testing.assert_array_equal(nav['days'], dates)
        assert set(trades.files) == set(nav.files)-{'days'} == set(cases.chiave)
        for _,raw in cases.iterrows():
            from types import SimpleNamespace
            a=trades[raw.chiave]
            row=SimpleNamespace(**raw.to_dict(),stop=a['stop'].sum())
            v=verifica(row, nav[raw.chiave], a, dist, None, detail)
            v.update(prova=row.prova,ramo=row.ramo)
            records.append(v)
        if (I/f'{area}_ordini.npz').is_file():
            for kind, sens in [('nav',nav),('ordini',trades)]:
                with np.load(I/f'{area}_{kind}.npz') as main:
                    for raw in cases.itertuples():
                        if raw.prova=='standard':
                            parent=f'{raw.periodo}_FULL_c1_{raw.ramo}_{raw.metodo}'
                        elif raw.prova=='stop_dopo' and raw.metodo=='B' and raw.periodo=='lungo':
                            parent=f'lungo_FULL_c1_{raw.ramo}_S'
                        else: continue
                        if parent in main.files:
                            assert np.array_equal(sens[raw.chiave],main[parent])
    tab=pd.DataFrame(records)
    tab.groupby(['area','prova']).agg(conti=('conti','sum'), ordini=('ordini','sum'), sedute=('sedute','sum'),
        errore_saldo=('errore_saldo','max'), margine_eseguiti=('margine_eseguiti','min'),
        posizioni_senza_minimo=('posizioni_senza_minimo','sum'),posizioni_senza_apertura=('posizioni_senza_apertura','sum')
        ).to_csv(O/f'sens_{area}.csv',float_format='%.12g')
    print(area, len(records), tab.ordini.sum(), tab.sedute.sum(), tab.errore_saldo.max(), tab.margine_eseguiti.min())
if '--sens' in sys.argv:
    sensibilita()
    sys.exit(0)

source='coppie' if paired else 'esiti'
db = pd.read_csv(I/f'{area}_{source}.csv')
assert db.chiave.is_unique and (db.area == area).all()
def casi():
    from itertools import product
    groups = ['FULL']+[f'{i:02}{a}' for i in range(1,16) for a in 'AB']
    standard = ['c1', 'c2', 's1', 's2']
    enhanced = standard + ['c0']
    if paired:
        yield from product(['lungo'], groups, standard, ['H','BP'], ('PM','PR','RM'))
        return
    yield from product(['lungo'], groups, standard, ['H','BP'], 'BPRMC')
    yield from product(['lungo'], ['FULL'], standard, ['H','BP'], 'GS')
    yield from product(['lungo'], ['FULL'], ['c0'], ['H','BP'], 'BC')
    yield from product(['breve'], groups, standard, ['H','BP','E','L','A'], 'BC')
    yield from product(['breve'], ['FULL'], ['c0'], ['H','BP','E','L','A'], 'BC')
    yield from product(['breve'], ['FULL'], enhanced, ['ETF'], 'B')
    yield from product(['ponte'], ['FULL'], enhanced, ['LIB','GRA'], 'VBC')
assert set(db.chiave) == {'_'.join(v) for v in casi()}
rows = []
with ExitStack() as stack:
    tags=('cn','co') if paired else ('nav','ordini')
    nav, trades = [stack.enter_context(np.load(I/f'{area}_{k}.npz')) for k in tags]
    if paired:
        for k, body in [('nav',nav),('ordini',trades)]:
            with np.load(I/f'{area}_sens{k}.npz') as ar:
                for branch in ['H','BP']:
                    np.testing.assert_array_equal(body[f'lungo_FULL_c1_{branch}_PR'], ar[f'lungo_{branch}_soloPR_C'])
    prev = {(lag, field): stack.enter_context(np.load(F/f'rev{lag}/esiti/{area}_{field}.npz'))
            for field in ('nav', 'ordini') for lag in (1, 2)}
    np.testing.assert_array_equal(nav['days'], dates)
    for lag in (1, 2):
        np.testing.assert_array_equal(prev[lag, 'nav']['days'], dates)
    assert set(trades.files) == set(nav.files)-{'days'} == set(db.chiave)
    assert len(nav.files) == len(db)+1 and len(trades.files) == len(db)
    for group, panel in db.groupby('gruppo'):
        with np.load(W/f'W31/privato/distanze/{group}_I.npz') as z:
            dist = z[area]
        for row in panel.itertuples():
            key = row.chiave
            assert key == '_'.join([row.periodo, group, row.scenario, row.ramo, row.metodo])
            rows.append(verifica(row, nav[key], trades[key], dist, prev))

df = pd.DataFrame(rows)
assert df.confronti_F04.sum() == (0 if paired else 31*4*2)
grouping = ['area', 'periodo', 'universo', 'scenario', 'metodo']
maximum = ['errore_saldo']
minimum = ['margine_eseguiti']
agg = {k: 'max' if k in maximum else 'min' if k in minimum else 'sum'
       for k in df.columns if k not in grouping}
out = df.groupby(grouping).agg(agg)
name='coppie' if paired else 'verifica'
out.to_csv(O/f'{name}_{area}.csv', float_format='%.12g')
print(area, 'massimo scarto', df.errore_saldo.max(), 'margine minimo', df.margine_eseguiti.min())
print(df.drop(columns=grouping+minimum+maximum).sum())
