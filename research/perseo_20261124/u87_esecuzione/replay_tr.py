"""Riscontro TR per ISIN delle tre riserve U87 sulle 98 aperture native U59/U75."""
import argparse
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path[:0] = [str(PROJECT/'u87'), str(PROJECT/'u75')]
import riserva
import conferma_locale
import audit_etf
from studio import stats

START = pd.Timestamp('2026-07-01')
BENCH = audit_etf.BM['TR']
RATE = audit_etf.RATE


def policies(market="TR"):
    shadow = pd.read_csv(PROJECT/'u86/results/BASE_RISERVA.csv.gz',parse_dates=['date']).query('market==@market and bps==15').set_index('date').sort_index()
    plan_rows = pd.read_csv(PROJECT/'u75/SEGNALI.csv',parse_dates=['date','known','local_known']).query('market==@market and bps==15')
    base = riserva.conti.planned(plan_rows, shadow.index, 'CONFERMA', 0)
    monthly, _ = riserva.decisions(shadow.core,shadow.benchmark,'mensile', 0)
    targets = {'U75':{}, 'mensile': monthly}
    for name in ('conferma_mensile','rientro_settimanale'):
        targets[name], _ = conferma_locale.signals(shadow.core, shadow.benchmark, plan_rows, name=='rientro_settimanale', 0)
    official = pd.concat([pd.read_csv(PROJECT/'u87'/filename,parse_dates=['date']).query('market==@market') for filename in ('NAV.csv.gz','NAV_CONFERMA.csv.gz')])
    books = {}
    for name, changes in targets.items():
        schedule = riserva.combine(base, changes)
        book = riserva.conti.simulate(shadow.core, shadow.benchmark, schedule, riserva.conti.Scenario('U87', 15,0))
        expected = official[official.method==name].set_index('date').nav.reindex(book.index)
        np.testing.assert_allclose(book.nav, expected, rtol=6e-12)
        books[name] = book
    return books, plan_rows


def check_initial(tape, published, parent_nav, selections):
    # The published U75 audit confirms inventory using a subsequent complete stop.
    # It can also be recovered from July 1 alone: one June position disappears in the
    # July plan and is sold entirely; the continuing June holding absorbs the remainder.
    pos, cash = published
    assert abs(cash) < 2e-6
    prev, now = selections.set_index('date').loc[[pd.Timestamp('2026-06-01'), START], ['a','b']].to_numpy()
    exited, = set(prev)-set(now)
    kept, = set(prev)&set(now)
    orders = audit_etf.source_rows('ORDINI.csv')
    sold = -orders.loc[(orders.date==START)&(orders.ticker==exited),'signed_notional_eur'].item()
    px = tape[START][0]
    initial = pd.Series(0.,index=pos.index)
    initial[exited] = sold/px[exited]
    initial[kept] = (parent_nav.iat[0]-sold)/px[kept]
    np.testing.assert_allclose(initial,pos,atol=2e-7,rtol=1e-10)
    return initial


def replay(book, initial, tape, observed, parent_nav, continuation=None):
    segment = book.loc[START:]
    prior = book.loc[book.index < START].iloc[-1]
    live = segment.iloc[0]
    core_value = prior.u44_units * live.u44
    pos = initial * core_value / parent_nav.iat[0]
    reserved_cash = prior.cash
    cash = reserved_cash
    reserve_units = prior.benchmark_units * live.broad_open / observed.at[START, BENCH]
    pos[BENCH] += reserve_units
    if continuation is not None:
        pos,cash,reserved_cash,reserve_units = continuation
        pos=pos.reindex(initial.index,fill_value=0.).copy()
    navs, orders, holdings = [], [], []
    for day, row in segment.iterrows():
        px, weights, rot, stops = tape[day]
        real = observed.loc[day]
        # Every held or targeted ISIN must have a genuine opening in this window.
        needed = pos.index[(pos.abs()>1e-8) | (weights.abs()>1e-8) | (pos.index==BENCH)]
        assert real.loc[needed].gt(0).all()
        opening = pos.dot(px) + cash
        before = pos.copy()
        cash_before = cash
        before_res = reserved_cash
        broad_before = reserve_units
        traded = 0.
        fee_open = 0.
        if rot or pd.notna(row.target):
            pos,cash,reserved_cash,reserve_units,changes = audit_etf.rebalance(opening,pos,px,weights,reserved_cash,reserve_units,row.target,row.target_benchmark)
            if pd.notna(row.target):
                assert row.known < day
            for isin, amount in changes.items():
                assert np.isfinite(real[isin])
                fee = 1+RATE*abs(amount)
                traded += amount
                fee_open += fee
                orders.append((day, 'REBALANCE', isin, px[isin], amount/px[isin], amount, fee, row.known))
        np.testing.assert_allclose(cash, cash_before-traded-fee_open, atol=2e-7)
        post_open = pos.dot(px) + cash
        np.testing.assert_allclose(post_open, opening-fee_open, atol=2e-7)
        for isin, fill in stops:
            qty = pos[isin]-(reserve_units if isin==BENCH else 0.)
            if qty > 1e-8:
                amount = qty*fill
                fee = 1+RATE*amount
                pos[isin] -= qty
                cash += amount-fee
                orders.append((day, 'STOP', isin, fill, -qty, -amount, fee, pd.NaT))
        assert cash>=reserved_cash-2e-6 and pos.min()>-1e-7
        navs.append((day,opening,post_open,row.nav,cash_before,before_res,broad_before,cash,reserved_cash,reserve_units,row.target,row.target_benchmark,row.known,rot))
        for isin in pos.index[(before.abs()>1e-8)|(pos.abs()>1e-8)]:
            holdings.append((day,isin,real[isin],before[isin],pos[isin]))
    nav = pd.DataFrame(navs, columns='date nav post_open aggregate cash_pre reserve_cash_pre index_units_pre cash_after_stops reserve_cash_post index_units_post new_core new_broad known core_rebalance'.split()).set_index('date')
    if continuation is None:
        np.testing.assert_allclose(nav.nav.iat[0], segment.nav.iat[0], rtol=1e-11)
    orders = pd.DataFrame(orders, columns='date kind isin price quantity signed_notional fee known_overlay'.split())
    holdings = pd.DataFrame(holdings, columns='date isin open_price quantity_pre quantity_after_stops'.split())
    return nav, orders, holdings


def official_check(nav, orders):
    original_nav = pd.read_csv(PROJECT/'u75/TR_PATRIMONIO.csv.gz',parse_dates=['date']).query('method=="CONFERMA"').set_index('date')
    original_orders = pd.read_csv(PROJECT/'u75/TR_ORDINI.csv',parse_dates=['date']).query('method=="CONFERMA"').rename(columns={'ticker':'isin'})
    key = ['date','kind','isin']
    left = orders.set_index(key).sort_index()
    right = original_orders.set_index(key).sort_index()
    pd.testing.assert_index_equal(left.index,right.index)
    np.testing.assert_allclose(left[['signed_notional','fee']],right[['signed_notional','fee']],atol=2e-6,rtol=0)
    pd.testing.assert_index_equal(nav.index, original_nav.index)
    np.testing.assert_allclose(nav.nav, original_nav.nav, atol=2e-6,rtol=0)
    return {'sessions':len(nav), 'orders':len(left),'isin':left.index.get_level_values('isin').nunique(),
            'largest_diff_nav_eur':(nav.nav-original_nav.nav).abs().max(),
            'largest_diff_notional_eur':(left.signed_notional-right.signed_notional).abs().max(),
            'largest_diff_fee_eur':(left.fee-right.fee).abs().max()}


def save(data,name):
    data.to_csv(HERE/name,index=False,float_format='%.13g',compression={'method':'gzip','mtime':0} if name.endswith('.gz') else None)


def main(archive):
    books, selections = policies()
    parent_nav = pd.read_csv(PROJECT/'u75/NAV_TR.csv.gz',parse_dates=['date']).query('method=="U44"').set_index('date').loc[START:,'nav']
    mapping = pd.read_csv(PROJECT/'u59/results/RACCORDO_ISIN.csv.gz').set_index('isin')
    initial, tape, _ = audit_etf.native_tape(archive, parent_nav, mapping)
    assert len(parent_nav) == len(tape) == 98
    initial = check_initial(tape,initial,parent_nav,selections)
    with ZipFile(archive) as archive_data:
        opens = pd.DataFrame({isin:audit_etf.prices(archive_data,isin,mapping.at[isin,'symbol']).open for isin in initial.index}).reindex(parent_nav.index)
    daily, trades, positions, summary = [], [], [], []
    for method, book in books.items():
        nav,orders,holdings = replay(book,initial,tape,opens,parent_nav)
        if method=='U75':
            audit = official_check(nav,orders)
        # Reconstruct every following opening from previous post-stop inventory and cash.
        inventory = holdings.pivot(index='date',columns='isin',values='quantity_after_stops').reindex(index=nav.index,columns=opens.columns).fillna(0.)
        needs = inventory.abs().gt(1e-8).shift(fill_value=False)
        assert (opens.notna()|~needs).all().all()
        expected = (inventory.shift()*opens).sum(axis=1)+nav.cash_after_stops.shift()
        np.testing.assert_allclose(expected.iloc[1:], nav.nav.iloc[1:], rtol=5e-12)
        for filename,frame in [(daily,nav.reset_index()),(trades,orders),(positions,holdings)]:
            filename.append(frame.assign(method=method))
        a, b = stats(nav.nav), stats(nav['aggregate'])
        summary.append(dict(method=method,start=nav.index[0],end=nav.index[-1],sessions=len(nav),initial_capital=nav.nav.iat[0],final_capital=nav.nav.iat[-1],
                            orders=len(orders),stop_orders=orders.kind.eq('STOP').sum(),fees=orders.fee.sum(),
                            net_return=a['total'],maxdd=a['maxdd'],peak=a['peak'],trough=a['trough'],
                            aggregate_return=b['total'],aggregate_maxdd=b['maxdd'],overlay_changes=nav.new_core.notna().sum()))
    summary = pd.DataFrame(summary)
    for col in ('net_return','maxdd','aggregate_return','aggregate_maxdd'):
        summary['delta_'+col+'_pp']=100*(summary[col]-summary.loc[summary.method=='U75',col].item())
    save(summary,'SINTESI.csv')
    save(pd.DataFrame([audit]),'REPLICA_U75.csv')
    save(pd.concat(daily,ignore_index=True),'NAV.csv.gz')
    save(pd.concat(trades,ignore_index=True),'ORDINI.csv')
    save(pd.concat(positions,ignore_index=True),'POSIZIONI.csv.gz')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('archive',type=Path,help='Percorso originale di OLC108_ETF_EUR_UNIVERSO_AMPIO_20261115.zip')
    main(parser.parse_args().archive)
