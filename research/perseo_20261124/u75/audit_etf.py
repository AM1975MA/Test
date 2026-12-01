"""Verifica degli ordini ETF in EUR per tutte le regole nella finestra TR."""
import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

from conti import METHODS
from dati import BM, HERE, JULY, PROJECT, prices, read, write
from studio import INITIAL, stats
from verifica_tr import RATE, source_rows


def native_tape(archive, reference, mapping):
    with open(archive,'rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==json.loads(
                    (PROJECT/'u59/results/QA_RANKING.json').read_text())['archive_olc108']
    base=source_rows('ORDINI.csv')
    stops=source_rows('STOP.csv').set_index(['date','ticker'])
    names=sorted(set(base.ticker)|{BM['TR']})
    with ZipFile(archive) as z:
        px=pd.DataFrame({t:prices(z,t,mapping.at[t,'symbol']).open for t in names}).reindex(reference.index)
    day1=base[(base.date==JULY)&base.signed_notional_eur.lt(0)].set_index('ticker')
    pos=(-day1.signed_notional_eur/px.loc[JULY]).reindex(names).fillna(0.)
    date,t=stops.index[0]
    assert date==pd.Timestamp('2026-07-02') and t in day1.index
    pos[t]+=stops.iloc[0].quantity*INITIAL*mapping.at[t,'scale']
    cash=reference.iloc[0]-pos.dot(px.loc[JULY])
    initial=pos.copy(),cash
    assert abs(cash)<2e-6
    tape={}
    for day,goal in reference.items():
        day_orders=base[base.date.eq(day)]
        traded=day_orders.ticker.unique()
        price=px.loc[day]
        assert price[pos>1e-8].notna().all() and price[traded].notna().all() and np.isfinite(price[BM['TR']])
        price=price.fillna(1.)
        np.testing.assert_allclose(pos.dot(price)+cash,goal,atol=2e-6,rtol=0)
        regular=day_orders[day_orders.kind.eq('REBALANCE')]
        for r in regular.itertuples():
            pos[r.ticker]+=r.signed_notional_eur/price[r.ticker]
            cash-=r.signed_notional_eur+r.cost_eur
        weights=pos*price/(pos.dot(price)+cash)
        weights=weights.where(weights.abs()>1e-10,0.)
        event=[]
        for r in day_orders[day_orders.kind.eq('STOP')].itertuples():
            fill=stops.at[(day,r.ticker),'fill_price']/mapping.at[r.ticker,'scale']
            np.testing.assert_allclose(pos[r.ticker]*fill,r.notional_eur,rtol=0,atol=1e-6)
            pos[r.ticker]=0.;cash+=r.notional_eur-r.cost_eur
            event.append((r.ticker,fill))
        tape[day]=(price,weights,not regular.empty,event)
    return initial,tape,base


def rebalance(value, held, price, weights, cash_reserve, index_units, target, target_bm):
    bench=BM['TR']
    net=value
    for _ in range(50):
        if pd.notna(target):
            cash_reserve=net*(1-target-target_bm)
            index_units=net*target_bm/price[bench]
        core=net-cash_reserve-index_units*price[bench]
        desired=weights*core
        desired[bench]+=index_units*price[bench]
        changes=desired-held*price
        active=changes[changes.abs()>value*1e-10]
        fee=len(active)+RATE*active.abs().sum()
        if abs(value-fee-net)<1e-9:
            return desired/price,net-desired.sum(),cash_reserve,index_units,active
        net=value-fee
    raise ArithmeticError('commissioni ETF non convergenti')


def replay(data):
    all_books=read(HERE/'NAV_TR.csv.gz',parse_dates=['date'])
    ref=all_books[all_books.method.eq('U44')].set_index('date').loc[JULY:].nav
    mapping=read(PROJECT/'u59/results/RACCORDO_ISIN.csv.gz').set_index('isin')
    initial,tape,official=native_tape(next(data.rglob('OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip')),ref,mapping)
    results=[];curves=[];trades=[]
    for method in METHODS:
        full=all_books[all_books.method.eq(method)].set_index('date')
        prior=full[full.index<JULY].iloc[-1]
        sub=full.loc[JULY:]
        live=sub.iloc[0]
        core=prior.u44_units*live.u44
        pos=initial[0]*(core/ref.iloc[0]);cash_reserve=prior.cash
        cash=cash_reserve+initial[1]*core/ref.iloc[0]
        index_units=prior.benchmark_units*live.broad_open/tape[JULY][0][BM['TR']]
        pos[BM['TR']]+=index_units
        out=[]; orders=[]
        for row in sub.itertuples():
            day=row.Index
            p,w,regular,stops=tape[day]
            opening=pos.dot(p)+cash
            if regular or pd.notna(row.target):
                pos,cash,cash_reserve,index_units,changes=rebalance(opening,pos,p,w,
                                        cash_reserve,index_units,row.target,row.target_benchmark)
                orders.extend(dict(date=day,kind='REBALANCE',ticker=t,signed_notional=v,fee=1+RATE*abs(v))
                              for t,v in changes.items())
            for t,fill in stops:
                qty=pos[t]-(index_units if t==BM['TR'] else 0.)
                if qty>1e-8:
                    amount=qty*fill;fee=1+RATE*amount
                    cash+=amount-fee;pos[t]-=qty
                    orders.append(dict(date=day,kind='STOP',ticker=t,signed_notional=-amount,fee=fee))
            assert cash>=cash_reserve-2e-6 and min(pos)>=-1e-7
            out.append(dict(date=day,nav=opening,aggregate=row.nav,cash_reserve=cash_reserve,
                            benchmark_reserve_units=index_units))
        out=pd.DataFrame(out).set_index('date')
        assert len(out)==98
        np.testing.assert_allclose(out.nav.iloc[0],sub.nav.iloc[0],rtol=1e-12)
        orders=pd.DataFrame(orders)
        if method=='U44':
            np.testing.assert_allclose(out.nav,ref,rtol=1e-10)
            key=['date','kind','ticker']
            lhs=orders.sort_values(key).set_index(key);rhs=official.sort_values(key).set_index(key)
            assert lhs.index.equals(rhs.index)
            np.testing.assert_allclose(lhs.signed_notional,rhs.signed_notional_eur,atol=2e-6,rtol=1e-10)
        if method=='U74':
            expected=read(PROJECT/'u74/COPPIA_TR_VERIFICA_ETF.csv',parse_dates=['date']).set_index('date')
            np.testing.assert_allclose(out.nav,expected.etf_replay,rtol=1e-10)
        curves.append(out.reset_index().assign(method=method));trades.append(orders.assign(method=method))
        results.append(dict(method=method,orders=len(orders),fees=orders.fee.sum(),**stats(out.nav)))
    write(pd.DataFrame(results),'TR_RISCONTRO.csv')
    write(pd.concat(curves),'TR_PATRIMONIO.csv.gz');write(pd.concat(trades),'TR_ORDINI.csv')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('inputs',type=Path)
    replay(p.parse_args().inputs)
