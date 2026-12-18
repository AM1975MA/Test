"""ET130 · Uscita e rientro, esperimenti indipendenti sugli stop UNICA di ET09."""
from pathlib import Path
import argparse
import hashlib
import math
import sys
import pandas as pd
import numpy as np

HERE = Path(__file__).resolve().parent
BASE = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(BASE / 'et126' / 'exit'))
import compare as old

LOCK = HERE / 'lock' / 'uscite.csv'
OUT = HERE / 'out'
M = ['USA', 'EU', 'TR']
FEE = .0015
# ET126 · et126/exit/scores.csv, righe 'all', commit fe4694fdec0743919ed5c46cbe12be3fd1c71e22
REFERENCE = {(13, 'USA'): (55, 20.752926), (13, 'EU'): (10, -30.6679055),
             (13, 'TR'): (36, 25.9942483), (14, 'USA'): (55, 293.155487),
             (14, 'EU'): (10, 646.846102), (14, 'TR'): (34, 498.393287)}


def triggers():
    h = old.csv(old.z9, 'et09/results/stop.csv.gz').query("scenario=='base' and rule=='UNICA'")
    a = old.csv(old.z5, 'et05/results/stop.csv').rename(columns={'symbol': 'ticker'})
    b = old.csv(old.z8, 'et08/results/stop.csv.gz').query("scenario=='base' and rule=='UNICA'")
    key = ['market', 'date', 'ticker']
    h = h.merge(a[key + ['exit', 'qty', 'end']], on=key, validate='1:1')
    h = h.merge(b[key + ['fill_price']].rename(columns={'fill_price': 'price8'}), on=key, validate='1:1')
    assert len(h) == len(a) == len(b) == 104
    for u, v in [('exit', 'fill_price'), ('price8', 'fill_price'), ('qty', 'quantity')]:
        np.testing.assert_allclose(h[u], h[v], atol=1e-8, rtol=0.)
    return h.sort_values(key).reset_index(drop=True)


def signal13(m, days, bm, q):
    # La soglia di k usa l'ultima chiusura prima di k. Stesse matrici prospettiche di ET09.
    b = pd.Series(q['close'][:, bm], index=pd.DatetimeIndex(q['calendar']))
    alarm = ((b / b.rolling(63, min_periods=50).max() <= .92)
             | (b / b.shift(5) <= .95)).shift(fill_value=False).loc[days].to_numpy()
    p = old.table('results/' + m + '_prob')
    f = p['5ET09'][:, :, 0] - p['5ET09'][:, :, 2]
    r = p['5min'][:, :, 2] - p['5ET09'][:, :, 2]
    return alarm, f, r


def signal14(k, j, close, ma, midpoint, end):
    # Nessuna lettura della chiusura alla data di acquisto. 0 denota cassa.
    for age in range(2, 7):
        if k + age >= end or k + age >= len(close):
            break
        t = k + age - 1
        if close[t, j] > close[t-1, j] and close[t, j] > ma[t, j] and close[t, j] >= midpoint:
            return age
    return 0


def expiry(q, k):
    events = np.flatnonzero(q['events'][k+1:]) + k + 1
    return min(k+21, events[0] if len(events) else len(q['dates']))


def lock(h):
    rows = []
    for m in M:
        days, tick, bm, th, q, close, ma = old.setup(m)
        alarm, f, r = signal13(m, days, bm, q)
        for x in h[h.market == m].itertuples():
            k, j = x.signal_index, tick.index(x.ticker)
            assert days[k] == x.date
            stop = alarm[k] or (f[k, j] >= .10 and r[k, j] >= .10)
            end = expiry(q, k)
            pc = q['PC'][k, j]
            age = signal14(k, j, close, ma, .5*(pc+x.fill_price), end)
            # La data di rientro è calcolata in sequenza dopo l'uscita UNICA.
            # Troncamento al primo rinnovo per escludere segnali successivi.
            offsets = old.entry_offsets(k, j, bm, x.fill_price, pc, close[:min(end+1,len(close))],
                                        ma, q['uneg'][k])
            base_age = offsets['SHOCK_DEPTH']
            rows.append(dict(event=x.Index, market=m, date=x.date.date(), alert=int(alarm[k]),
                             f_signal=int(f[k, j] >= .10), r_signal=int(r[k, j] >= .10),
                             f9_stop=th['F9'][k, j], candidate_stop=.055 if stop else 0,
                             shock_age=base_age if k+base_age<end else 0, candidate_age=age))
    a = pd.DataFrame(rows)
    assert a.event.nunique() == len(h)
    a.to_csv(LOCK, index=False, float_format='%.17g')
    print(LOCK.name, hashlib.sha256(LOCK.read_bytes()).hexdigest())


def score(h):
    frozen = pd.read_csv(LOCK, float_precision='round_trip', parse_dates=['date']).set_index('event')
    assert frozen.index.is_unique and len(frozen) == len(h)
    rows = []
    for m in M:
        days, tick, bm, th, q, close, ma = old.setup(m)
        for x in h[h.market == m].itertuples():
            k, j = x.signal_index, tick.index(x.ticker)
            z = frozen.loc[x.Index]
            assert x.date == z.date == days[k] and x.market == z.market
            assert z.f9_stop == th['F9'][k, j]
            assert z.candidate_stop == (.055 if (z.alert or z.f_signal and z.r_signal) else 0.)
            assert abs(old.sell(q, k, j, .055) - x.fill_price) < 1e-9
            assert abs(x.quantity*x.fill_price*FEE + .0001 - x.fee) < 1e-9
            qty = x.quantity * 10000
            capital = qty * x.fill_price
            cash = capital * (1-FEE) - 1
            assert cash > 1
            obs, op = q['observed'][:, j], q['O'][:, j]

            def add(layer, until, ref, nxt, a, b, changed):
                rows.append(dict(layer=layer, market=m, event=x.Index, date=x.date.date(),
                                 end=days[until].date(), ref_bp=ref, new_bp=nxt, delta_bp=nxt-ref,
                                 active_ref=int(a), active_new=int(b), changed=int(changed)))
            if k + 5 < len(days) and obs[k+5]:
                def exit_value(threshold):
                    price = old.sell(q, k, j, threshold) if threshold else None
                    if price is None:
                        return 0., None
                    net = qty * price * (1-FEE) - 1
                    return (net-qty*op[k+5])*1e4/capital, price
                ref, p0 = exit_value(z.f9_stop)
                nxt, p1 = exit_value(z.candidate_stop)
                add(13, k+5, ref, nxt, p0 is not None, p1 is not None, p0 != p1)

            end = expiry(q, k)
            assert min(pd.Timestamp(x.end), days[min(k+21, len(days)-1)]) == days[min(end, len(days)-1)]
            offsets = old.entry_offsets(k, j, bm, x.fill_price, q['PC'][k, j], close, ma, q['uneg'][k])
            if end >= len(days) or not obs[end] or not all(obs[k+a] for a in offsets.values() if k+a < end):
                continue
            assert z.shock_age == (offsets['SHOCK_DEPTH'] if k+offsets['SHOCK_DEPTH']<end else 0)
            age = z.candidate_age
            assert not age or (2 <= age <= 6 and k+age < end)
            if age and not obs[k+age]:
                continue

            def reentry_value(delay):
                if not delay:
                    return 0.
                units = (cash - 1) / (op[k+delay]*(1+FEE))
                return (units*op[end]*(1-FEE) - 1 - cash)*1e4/cash
            add(14, end, reentry_value(z.shock_age), reentry_value(age),
                bool(z.shock_age), bool(age), age != z.shock_age)
    d = pd.DataFrame(rows)
    assert not d.duplicated(['layer', 'event']).any()
    assert np.isfinite(d[['ref_bp', 'new_bp', 'delta_bp']]).all().all()
    return d


def results(scored, h):
    scored = scored.assign(month=scored.date.astype(str).str[:7])
    monthly = scored.groupby(['layer', 'market', 'month'], as_index=False).agg(
        n=('event', 'size'), ref=('ref_bp', 'mean'), new=('new_bp', 'mean'))
    monthly['simple'] = 0.
    monthly['layer'] = 'L' + monthly.layer.astype(str)
    out = []
    for (layer, m), v in scored.groupby(['layer', 'market']):
        n, mean = REFERENCE[layer, m]
        # ET126 controlla i risultati sul medesimo campione. Una quotazione assente
        # per il nuovo rientro esclude il caso per entrambe le regole.
        assert len(v) <= n
        if n == len(v):
            assert abs(v.ref_bp.mean() - mean) < 1e-6
        k = math.ceil(.10*len(v))
        out.append(dict(layer='L'+str(layer), market=m, triggers=(h.market==m).sum(),
                        valid_et126=n, valid=len(v), dates=v.date.nunique(), months=v.month.nunique(),
                        ref_bp=v.ref_bp.mean(), new_bp=v.new_bp.mean(), delta_bp=v.delta_bp.mean(),
                        median_delta_bp=v.delta_bp.median(),
                        delta_omit3_bp=v.delta_bp.sort_values().iloc[:-3].mean(),
                        ref_worst10_bp=v.ref_bp.nsmallest(k).mean(), new_worst10_bp=v.new_bp.nsmallest(k).mean(),
                        active_ref=v.active_ref.sum(), active_new=v.active_new.sum(), changed=v.changed.sum(),
                        improves=(v.delta_bp > 1e-8).sum(), worsens=(v.delta_bp < -1e-8).sum()))
    assert len(out) == 6 and monthly.n.sum() == len(scored)
    event = pd.DataFrame(out)
    # Solo impronta dei differenziali simulati dei singoli eventi.
    raw = scored.to_csv(index=False, float_format='%.10g').encode()
    (OUT / 'uscite_eventi.sha256').write_text(hashlib.sha256(raw).hexdigest()+'\n')
    event.to_csv(OUT/'uscite_eventi.csv', index=False, float_format='%.12g')
    monthly.to_csv(OUT/'uscite.csv', index=False, float_format='%.12g')
    print(event.to_string(index=False))
    print(monthly.groupby(['layer','market'])[['ref','new']].mean())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    flags = parser.add_mutually_exclusive_group(required=True)
    flags.add_argument('--lock', action='store_true')
    flags.add_argument('--score', action='store_true')
    args = parser.parse_args()
    h = triggers()
    if args.lock:
        lock(h)
    else:
        results(score(h), h)
