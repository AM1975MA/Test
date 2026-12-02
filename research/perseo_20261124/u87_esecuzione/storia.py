"""Replica per titolo partendo da 10.000 e confronta i calendari sul medesimo nastro."""
import argparse
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0,str(PROJECT/'u87_rientro'))
import rientro
import replay_tr
sys.path.insert(0,str(PROJECT/'u87_adozione'))
from adozione import select

START_TAIL = pd.Timestamp('2026-07-01')
BENCH = replay_tr.audit_etf.BM
FEE = .0015


def read(name):
    return pd.read_csv(HERE/name,parse_dates=['date'],float_precision='round_trip')


def write(frame,name):
    frame.to_csv(HERE/name,index=False,float_format='%.16g',
                 compression={'method':'gzip','mtime':0} if name.endswith('.gz') else None)


def export_tail(path):
    ref = pd.read_csv(PROJECT/'u75/NAV_TR.csv.gz',parse_dates=['date']).query('method=="U44"').set_index('date').loc[START_TAIL:,'nav']
    mapping = pd.read_csv(PROJECT/'u59/results/RACCORDO_ISIN.csv.gz').set_index('isin')
    initial,tape,orders = replay_tr.audit_etf.native_tape(path,ref,mapping)
    with ZipFile(path) as archive:
        px = pd.DataFrame({t:replay_tr.audit_etf.prices(archive,t,mapping.at[t,'symbol']).open for t in initial[0].index}).reindex(ref.index)
    days,lines = [],[]
    for date,(mark,weights,regular,stops) in tape.items():
        days.append(dict(market='TR',date=date,nav_u44=ref.at[date],regular=regular))
        fills = dict(stops)
        for ticker in mark.index:
            lines.append(dict(market='TR',date=date,ticker=ticker,mark=mark[ticker],observed=pd.notna(px.at[date,ticker]),
                              core_weight=weights[ticker],stop_fill=fills.get(ticker,np.nan)))
    write(pd.DataFrame(days),'GIORNI_CODA_TR.csv.gz')
    write(pd.DataFrame(lines),'NASTRO_CODA_TR.csv.gz')
    assert set(orders.date).issubset(ref.index)


def instrument_tape(market):
    days = read('GIORNI_STORIA.csv.gz').query('market==@market')
    lines = read('NASTRO_STORIA.csv.gz').query('market==@market')
    orders = read('ORDINI_U44_STORIA.csv.gz').query('market==@market')
    tail = read(f'NASTRO_CODA_{market}.csv.gz')
    incoming = lines[(lines.date==START_TAIL)&(lines.pre_units.abs()>1e-8)]
    common = incoming.merge(tail[tail.date==START_TAIL],on='ticker',suffixes=('_old','_new'),validate='1:1')
    assert len(common)==len(incoming)
    np.testing.assert_allclose(common.mark_old,common.mark_new,rtol=5e-8)
    days = pd.concat([days[days.date<START_TAIL],read(f'GIORNI_CODA_{market}.csv.gz')],ignore_index=True)
    lines = pd.concat([lines[lines.date<START_TAIL],tail],ignore_index=True)
    tail_orders = replay_tr.audit_etf.source_rows('ORDINI.csv') if market=='TR' else read(f'ORDINI_U44_CODA_{market}.csv.gz')
    orders = pd.concat([orders,tail_orders],ignore_index=True)
    dates = pd.DatetimeIndex(days.date)
    assert dates.is_unique and dates.is_monotonic_increasing
    names = pd.Index(sorted(lines.ticker.unique()))
    def matrix(col,fill):
        frame = lines.pivot(index='date',columns='ticker',values=col).reindex(index=dates,columns=names)
        return frame.where(frame.notna(),fill).to_numpy(dtype=float)
    return (days.set_index('date'),names,matrix('mark',np.nan),matrix('observed',False).astype(bool),
            matrix('core_weight',0.),matrix('stop_fill',np.nan),orders)


def rebalance(nav,pos,px,weights,cash_reserve,index_units,benchmark,target,broad):
    value = nav
    for _ in range(50):
        if np.isfinite(target):
            cash_reserve = value*(1-target-broad)
            index_units = value*broad/px[benchmark]
        investable = value - cash_reserve - index_units*px[benchmark]
        amounts = weights*investable
        amounts[benchmark] += index_units*px[benchmark]
        delta = amounts-pos*px
        active = np.abs(delta)>nav*1e-10
        fee = active.sum()+FEE*abs(delta[active]).sum()
        if abs(nav-fee-value)<1e-9:
            return amounts/px, value-amounts.sum(), cash_reserve,index_units,delta,active
        value = nav-fee
    raise ArithmeticError('commissioni ETF non convergenti')


def simulate(market, tape, book):
    days,names,marks,observed,weights,stops,_ = tape
    index = names.get_loc(BENCH[market])
    instructions = book.reindex(days.index)
    pos = np.zeros(len(names))
    cash, reserve, index_units = 10000.,0.,0.
    paths,orders = [],[]
    pending = None
    for i,day in enumerate(days.index):
        mark = marks[i]
        assert np.isfinite(mark[(abs(pos)>1e-8)|(weights[i]>1e-8)]).all()
        px = np.where(np.isfinite(mark),mark,1.)
        assert np.isfinite(mark[index]) and px.min()>0
        nav = cash+pos@px
        cash_before = cash
        movements = fees = 0.
        row = instructions.iloc[i]
        if pd.notna(row.target):
            assert row.known<day
            pending = (row.target,row.target_benchmark)
        deferred = False
        execute = days.regular.iat[i] or pending is not None
        if execute:
            desired = pending if pending is not None else (np.nan,np.nan)
            proposed = rebalance(nav,pos,px,weights[i],reserve,index_units,index,*desired)
            if np.any(proposed[-1] & ~observed[i]):
                assert pending is not None
                deferred = True
                execute = days.regular.iat[i]
                if execute:
                    proposed = rebalance(nav,pos,px,weights[i],reserve,index_units,index,np.nan,np.nan)
            else:
                pending = None
        if execute:
            pos,cash,reserve,index_units,amounts,active = proposed
            assert observed[i,active].all()
            for k in np.flatnonzero(active):
                amount = amounts[k]
                fee = 1+FEE*abs(amount)
                orders.append((day,'REBALANCE',names[k],px[k],amount,fee,observed[i,k]))
                movements += amount
                fees += fee
        for k in np.flatnonzero(np.isfinite(stops[i])):
            qty = pos[k]-(index_units if k==index else 0.)
            if qty>1e-8:
                assert observed[i,k]
                amount = -qty*stops[i,k]
                fee = 1+FEE*abs(amount)
                cash -= amount+fee
                pos[k] -= qty
                movements += amount
                fees += fee
                orders.append((day,'STOP',names[k],stops[i,k],amount,fee,observed[i,k]))
        np.testing.assert_allclose(cash,cash_before-movements-fees,atol=2e-6,rtol=0.)
        assert cash>=reserve-2e-6 and min(pos)>=-1e-7
        paths.append((day,nav,cash,reserve,index_units,fees,deferred))
    return (pd.DataFrame(paths,columns='date nav cash_post reserve_cash_post reserve_units fees deferred'.split()).set_index('date'),
            pd.DataFrame(orders,columns='date kind ticker price signed_notional fee opening_observed'.split()))


def check_parent(nav,trades,tape):
    source = tape[-1].rename(columns={'signed_notional_eur':'signed_notional','cost_eur':'fee'})
    keys = ['date','kind','ticker']
    a = source.set_index(keys).sort_index()
    b = trades.set_index(keys).sort_index()
    pd.testing.assert_index_equal(a.index,b.index)
    err = abs(a[['signed_notional','fee']]-b[['signed_notional','fee']]).max()
    err_nav = abs(nav.nav-tape[0].nav_u44).max()
    assert err.max()<5e-5 and err_nav<5e-5
    return dict(max_abs_nav=err_nav,max_abs_notional=err.signed_notional,max_abs_fee=err.fee)


def run():
    prices, plans = rientro.read_inputs()
    navs, orders, results, audits = [],[],[],[]
    for market in rientro.riserva.MARKETS:
        frame = prices.query('market==@market and bps==15').set_index('date').sort_index()
        p = plans.query('market==@market and bps==15')
        rules,_ = rientro.schedules(frame,p)
        books = rientro.books_for(frame,p,rules)
        adopted,_ = select(books['U75'].nav,books['mensile'].nav,rules['mensile'])
        books.update(rientro.books_for(frame,p,{'adozione':adopted}))
        tape = instrument_tape(market)
        parent = books['U75'].copy()
        parent['target'] = np.nan
        books = {'U44':parent,**books}
        for method,b in books.items():
            nav,trades = simulate(market,tape,b)
            navs.append(nav.reset_index().assign(market=market,method=method))
            orders.append(trades.assign(market=market,method=method))
            audit = check_parent(nav,trades,tape) if method=='U44' else {}
            stale = trades[~trades.opening_observed]
            audits.append(dict(market=market,method=method,openings=len(nav),orders=len(trades),stop_orders=trades.kind.eq('STOP').sum(),
                               deferred_sessions=int(nav.deferred.sum()),orders_missing_open=len(stale),notional_missing_open=stale.signed_notional.abs().sum(),**audit))
            windows = {'nativo':nav,'fino_luglio':nav.loc[:START_TAIL],'dal_2023':nav.loc['2023':],'dal_2024':nav.loc['2024':],'coda':nav.loc[START_TAIL:]}
            for window,sub in windows.items():
                results.append(dict(market=market,method=method,window=window,start=sub.index[0],end=sub.index[-1],**rientro.riserva.stats(sub.nav)))
    full = pd.concat(navs)
    cycles = pd.read_csv(PROJECT/'u73/confronto_completo/MESI.csv',parse_dates=['start','end']).query('model=="U44"')
    rng = np.random.default_rng(8701)
    ix = ((rng.integers(0,82,(5000,14))[:,:,None]+np.arange(6))%82).reshape(5000,-1)[:,:82]
    intervals = []
    for market,g in full.groupby('market'):
        dates = cycles[cycles.market==market].sort_values('start')
        assert len(dates)==82
        nav = g.pivot(index='date',columns='method',values='nav')
        assert nav.index[-1]==pd.Timestamp('2026-11-13')
        def growth(method):
            series = nav[method]
            logs = np.log(series.loc[dates.end].to_numpy()/series.loc[dates.start].to_numpy())
            return np.expm1(logs[ix].sum(axis=1)*365.25/(dates.end.max()-dates.start.min()).days)
        for method,control in [('mensile','U75'),('settimanale','U75'),('uscite_fisse','conferma_mensile')]:
            lo,hi = np.quantile(growth(method)-growth(control),[.025,.975])
            intervals.append(dict(market=market,method=method,control=control,months=82,lo95=lo,hi95=hi))
    write(pd.DataFrame(intervals),'INTERVALLI_STORIA.csv')
    for table,file in [(pd.concat(navs),'NAV_STORIA.csv.gz'),(pd.concat(orders),'ORDINI_STORIA.csv.gz'),
                       (pd.DataFrame(results),'SINTESI_STORIA.csv'),(pd.DataFrame(audits),'AUDIT_STORIA.csv')]:
        write(table,file)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archivio-coda',type=Path,help='Rigenera la coda TR con OLC108 originale')
    args = parser.parse_args()
    if args.archivio_coda: export_tail(args.archivio_coda)
    run()
