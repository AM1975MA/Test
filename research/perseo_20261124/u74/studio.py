"""Simula la riserva di liquidità sul patrimonio netto della strategia U44."""
from dataclasses import dataclass
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
START = pd.Timestamp('2020-01-02')
JULY = pd.Timestamp('2026-07-01')
COMPLETE = pd.Timestamp('2026-11-02')
INITIAL = 10_000.
MARKETS = ('USA', 'EU', 'TR')


@dataclass(frozen=True)
class Case:
    name: str
    bps: int = 15
    trigger: float = .08
    lag: int = 0
    tickets: int = 2


CASES = [Case('BASE'), Case('SOGLIA_6', trigger=.06), Case('SOGLIA_10', trigger=.10),
         Case('RITARDO', lag=1), Case('COSTI_30', bps=30, tickets=4),
         Case('STRESS', bps=30, lag=1, tickets=4)]


def read(source, **options):
    return pd.read_csv(source, float_precision='round_trip', **options)


def save(frame, name):
    extra = {'compression': {'method': 'gzip', 'mtime': 0}} if name.endswith('.gz') else {}
    frame.to_csv(HERE / name, index=False, float_format='%.13g', **extra)


def curves():
    reference = read(PROJECT / 'u73/confronto_completo/NAV.csv.gz', parse_dates=['date']).query("model=='U44'")
    curves = {}
    for market in MARKETS:
        history = read(PROJECT / f'u60/results/NAV_{market}.csv.gz', parse_dates=['date']).query(
            "layer=='U44_COMPLETO' and role=='U44' and lag==0 and confirm==0 and slip==0")
        if market == 'USA':
            with ZipFile(next((PROJECT / 'archivi').glob('PERSEO_U44_*.zip'))) as arc:
                tail = read(arc.open('u44_veto/results/NAV.csv'), parse_dates=['date']).query(
                    "phase=='POST_LUGLIO' and model=='RICCO'").rename(columns={'cost': 'bps'})
        else:
            version = 'u56' if market == 'EU' else 'u59'
            tail = read(PROJECT / version / 'results/NAV.csv', parse_dates=['date']).query(
                "rule=='U44' and lag==0 and confirm==0 and slip==0")
        for bps in (15, 30):
            old = history[history.bps.eq(bps)].set_index('date').nav.sort_index()
            new = tail[tail.bps.eq(bps)].set_index('date').nav.sort_index()
            assert old.index[0] == START and old.index[-1] == JULY == new.index[0]
            series = pd.concat([old, old.iloc[-1] * new.iloc[1:] / new.iloc[0]])
            assert series.index.is_unique and series.gt(0).all() and series.notna().all()
            if bps == 15:
                common = reference[reference.market.eq(market)].set_index('date').pre
                np.testing.assert_array_equal(series.loc[:COMPLETE].index, common.index)
                np.testing.assert_allclose(series.loc[:COMPLETE] * INITIAL, common, rtol=2e-12)
            curves[market, bps] = series
    end = min(s.index[-1] for s in curves.values())
    assert all(end in s.index for s in curves.values())
    return {k: v.loc[:end] for k, v in curves.items()}


def instructions(nav, case):
    peak = nav.rolling(63).max()
    mean = nav.rolling(20).mean()
    dates = nav.index
    weeks = dates.to_period('W-SUN')
    changes = {}
    protected = False
    for i in np.flatnonzero(weeks[1:] != weeks[:-1]) + 1:
        j = i - 1
        if pd.isna(peak.iloc[j]):
            continue
        below = nav.iloc[j] / peak.iloc[j] - 1
        distance = nav.iloc[j] / mean.iloc[j] - 1
        cut = not protected and below <= -case.trigger and distance < 0
        restore = protected and distance > 0
        if cut or restore:
            protected = cut
            when = i + case.lag
            if when < len(nav):
                changes[dates[when]] = (0.5 if cut else 1., dates[j], below, distance)
    return changes


def account(nav, rules, case):
    units, cash = INITIAL / nav.iloc[0], 0.
    rows = []
    fee_rate = case.bps / 10_000
    for date, price in nav.items():
        risky = units * price
        value = risky + cash
        fee = delta = 0.
        weight, known, draw, trend = rules.get(date, (np.nan, pd.NaT, np.nan, np.nan))
        if date in rules:
            # Weight is a fraction of post-fee wealth. Balance both sides of the trade.
            difference = weight * (value - case.tickets) - risky
            sign = np.sign(difference)
            delta = difference / (1 + sign * weight * fee_rate)
            if abs(delta) > 1e-10:
                fee = case.tickets + fee_rate * abs(delta)
                units += delta / price
                cash -= delta + fee
                assert abs(risky + delta - weight * (value - fee)) < 1e-7
        after = units * price + cash
        assert min(cash,units) > -1e-7 and abs(after - value + fee) < 1e-7
        rows.append((date, price, value, after, units, cash, units * price / after,
                     weight, known, draw, trend, delta, fee))
    return pd.DataFrame(rows, columns=['date','u44','pre','post','units','cash','exposure','target',
             'known','signal_dd','signal_trend','trade','fee']).set_index('date')


def verify_balances(nav, ledger, case):
    value = INITIAL
    risky = INITIAL
    for i, row in enumerate(ledger.itertuples()):
        np.testing.assert_allclose(value, row.pre, rtol=1e-11)
        # Second account uses money balances, no units or trading solver.
        if pd.notna(row.target):
            assert row.known < row.Index
            invested = (value - row.fee) * row.target
            np.testing.assert_allclose(abs(invested - risky) * case.bps / 1e4 + case.tickets,
                                       row.fee, atol=1e-9)
            risky = invested
            value -= row.fee
        if i+1 < len(nav):
            change = nav.iloc[i+1] / nav.iloc[i] - 1
            value += risky * change
            risky *= 1 + change


def verify_weekly_prefix(nav, case):
    # A truncated future must never alter past decisions.
    for cutoff in (len(nav)//3, 2*len(nav)//3, nav.index.get_loc(JULY), len(nav)-6):
        short = instructions(nav.iloc[:cutoff], case)
        full = instructions(nav, case)
        assert short == {d:p for d,p in full.items() if d < nav.index[cutoff]}


def stats(s):
    years = (s.index[-1] - s.index[0]).days / 365.25
    dd = s / s.cummax() - 1
    trough = dd.idxmin()
    gain = s.iloc[-1] / s.iloc[0]
    return dict(total=gain-1, cagr=gain**(1/years)-1, maxdd=dd.min(),
                peak=s.loc[:trough].idxmax(), trough=trough, final=INITIAL*gain)


def intervals(book):
    actions = book.loc[book.target.notna()]
    records = []
    for date, row in actions.loc[actions.target.eq(.5)].iterrows():
        subsequent = actions.loc[(actions.index > date) & actions.target.eq(1)]
        closed = not subsequent.empty
        end = subsequent.index[0] if closed else book.index[-1]
        final = book.at[end,'post' if closed else 'pre']
        alt = final / row.pre - 1
        ref = book.at[end,'u44'] / row.u44 - 1
        records.append(dict(start=date,end=end,closed=closed,signal=row.known,
                            u44=ref,protected_return=alt,delta=alt-ref,log_delta=np.log1p(alt)-np.log1p(ref)))
    gaps = pd.DataFrame(records)
    np.testing.assert_allclose(gaps.log_delta.sum(), np.log(book.pre.iloc[-1]/INITIAL /
                                    (book.u44.iloc[-1]/book.u44.iloc[0])), atol=1e-10)
    return gaps


def attribution():
    raw = read(PROJECT/'u59/results/ORDINI.csv',parse_dates=['date']).query(
        "rule=='U44' and bps==15 and lag==0 and slip==0 and confirm==0")
    cat = read(PROJECT/'u64/results/CATALOGO_TR.csv').set_index('isin')
    results = []
    for left,right in [('2026-09-01','2026-10-01'),('2026-10-01','2026-11-02')]:
        start,end=pd.Timestamp(left),pd.Timestamp(right)
        assert raw.loc[(raw.date>start)&(raw.date<end)].empty
        buys = raw.loc[raw.date.eq(start) & raw.signed_notional_eur.gt(0)].set_index('ticker')
        sells = raw.loc[raw.date.eq(end) & raw.signed_notional_eur.lt(0)].set_index('ticker')
        assert set(buys.index)==set(sells.index) and len(buys)==2
        for ticker in buys.index:
            a,b=buys.at[ticker,'notional_eur'],sells.at[ticker,'notional_eur']
            results.append(dict(start=start,end=end,isin=ticker,ticker=cat.at[ticker,'symbol'],
                      name=cat.at[ticker,'product_name'],entry=a,exit=b,gross_return=b/a-1))
    save(pd.DataFrame(results),'POSIZIONI_TR.csv')


def analyze():
    series = curves()
    common_end = min(s.index[-1] for s in series.values())
    calendar = read(PROJECT/'u73/confronto_completo/MESI.csv',parse_dates=['start','end']).query("model=='U44'")
    summary, books, episodes, months, uncertainty = [],[],[],[],[]
    time_windows = [('INTERO',START,common_end),('82_CICLI',START,COMPLETE),
                    ('PRIMA_2024',START,pd.Timestamp('2024-01-02')),
                    ('2024_GIUGNO26',pd.Timestamp('2024-01-02'),JULY),('FINO_GIUGNO26',START,JULY),
                    ('RECENTE',JULY,common_end),('RECENTE_4_CICLI',JULY,COMPLETE)]
    rand=np.random.default_rng(7444)
    starts=rand.integers(0,82,size=(10000,14))
    blocks=((starts[:,:,None] + np.arange(6))%82).reshape(10000,-1)[:,:82]
    for market in MARKETS:
        for case in CASES:
            nav=series[market,case.bps]
            book=account(nav,instructions(nav,case),case)
            if case.name=='BASE':
                verify_balances(nav,book,case)
                verify_weekly_prefix(nav,case)
                books.append(book.reset_index().assign(market=market))
                episodes.append(intervals(book).assign(market=market))
            portfolios={'U44':nav,'PROTEZIONE':book.pre}
            if case.name=='BASE':
                avg=book.exposure.iloc[:-1].mean()
                dates=nav.index[~nav.index.to_period('M').duplicated()]
                orders={day:(avg,pd.NaT,np.nan,np.nan) for day in dates}
                portfolios['QUOTA_MEDIA']=account(nav,orders,case).pre
            for window,left,right in time_windows:
                sub=book.loc[left:right]
                for method,curve in portfolios.items():
                    s=curve.loc[left:right]
                    assert s.index[0]==left and s.index[-1]==right
                    summary.append(dict(market=market,case=case.name,window=window,method=method,
                                        start=left,end=right,**stats(s)))
            if case.name!='BASE':
                continue
            cycles=calendar[calendar.market.eq(market)].sort_values('start')
            assert len(cycles)==82
            records=[]
            for row in cycles.itertuples():
                ref=nav.at[row.end]/nav.at[row.start]-1
                alt=book.pre.at[row.end]/book.pre.at[row.start]-1
                np.testing.assert_allclose(ref,row.net,atol=2e-12)
                records.append(dict(start=row.start,end=row.end,u44=ref,protection=alt,delta=alt-ref))
            frame=pd.DataFrame(records)
            months.append(frame.assign(market=market))
            b=np.log1p(frame.u44.to_numpy()); a=np.log1p(frame.protection.to_numpy())
            factor=365.25/(COMPLETE-START).days
            distribution=np.exp(a[blocks].sum(axis=1)*factor)-np.exp(b[blocks].sum(axis=1)*factor)
            uncertainty.append(dict(market=market,delta_cagr=np.exp(a.sum()*factor)-np.exp(b.sum()*factor),
                        lower=np.quantile(distribution,.025),upper=np.quantile(distribution,.975),
                        wins=(frame.delta>1e-9).sum(),losses=(frame.delta< -1e-9).sum()))
    save(pd.DataFrame(summary),'SINTESI.csv')
    save(pd.concat(books),'CONTI_GIORNALIERI.csv.gz')
    save(pd.concat(episodes),'EPISODI.csv')
    save(pd.concat(months),'MESI.csv')
    save(pd.DataFrame(uncertainty),'INCERTEZZA.csv')
    attribution()


if __name__=='__main__':
    analyze()
