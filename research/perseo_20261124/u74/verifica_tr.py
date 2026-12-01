"""Verifica della finestra TR usando prezzi Xetra, ordini U44 e ticket per ETF."""
import argparse
import gzip
import hashlib
import json
from zipfile import ZipFile

import numpy as np
import pandas as pd
from studio import HERE, PROJECT, JULY, INITIAL, read, save, stats

RATE = .0015


def source_rows(name):
    return read(PROJECT / 'u59/results' / name, parse_dates=['date']).query(
        "rule=='U44' and bps==15 and lag==0 and confirm==0 and slip==0")


def prices(archive, isin, symbol):
    flags = json.loads(archive.read('OLC108/data/SOURCE_BAR_QUARANTINE.json'))
    banned = [pd.Timestamp(r['date']) for r in flags if r['isin'] == isin]
    with archive.open('OLC108/data/prices/' + symbol + '.csv.gz') as compressed:
        with gzip.GzipFile(fileobj=compressed) as csv:
            frame = read(csv, parse_dates=['date']).set_index('date')
    valid = ~frame.index.isin(banned) & frame.volume.gt(0)
    return pd.DataFrame({'open': frame.adj_open.where(valid & frame.adj_close.div(frame.close).gt(0)),
                         'close': frame.adj_close.where(valid & frame.observed)})


def allocate(value, held, weights, reserve, target):
    """Mantiene il cash riservato o imposta la sua nuova quota al netto dei costi."""
    net = value
    for _ in range(50):
        keep = reserve if pd.isna(target) else (1-target)*net
        desired = (net-keep)*weights
        trade = desired - held
        involved = abs(trade) > value*1e-10
        fee = involved.sum() + RATE*abs(trade[involved]).sum()
        if abs(value-fee-net) < 1e-9:
            return desired, net-desired.sum(), keep, fee, trade[involved]
        net = value-fee
    raise ArithmeticError('mancata convergenza costi')


def replay(archive_path, pair=False):
    with open(archive_path,'rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest()
    audit=json.loads((PROJECT/'u59/results/QA_RANKING.json').read_text())
    assert digest == audit['archive_olc108']
    prefix='COPPIA_' if pair else ''
    ledger='COPPIA_CONTI.csv.gz' if pair else 'CONTI_GIORNALIERI.csv.gz'
    book=read(HERE/ledger,parse_dates=['date']).query("market=='TR'").set_index('date').loc[JULY:]
    orders=source_rows('ORDINI.csv')
    stops=source_rows('STOP.csv').set_index(['date','ticker'])
    mapping=read(PROJECT/'u59/results/RACCORDO_ISIN.csv.gz').set_index('isin')
    tickers=sorted(orders.ticker.unique())
    with ZipFile(archive_path) as arc:
        frames={t:prices(arc,t,mapping.at[t,'symbol']) for t in tickers}
    op=pd.DataFrame({t:x.open for t,x in frames.items()}).reindex(book.index)
    close=pd.DataFrame({t:x.close for t,x in frames.items()})
    native=book.u44*INITIAL
    # Positions carried into July: first asset liquidated at the open, second sold in
    # part at the open and in full at the next day's stop. Only used for U44 reconstruction.
    start=orders[(orders.date==JULY) & orders.signed_notional_eur.lt(0)].set_index('ticker')
    pos=(-start.signed_notional_eur/op.loc[JULY]).reindex(tickers).fillna(0.)
    first_stop=stops.iloc[0]; stop_date,stop_name=stops.index[0]
    assert stop_date == pd.Timestamp('2026-07-02') and stop_name in start.index
    pos[stop_name]+=first_stop.quantity*INITIAL*mapping.at[stop_name,'scale']
    cash=native.iloc[0]-pos.dot(op.loc[JULY])
    assert abs(cash)<1e-5
    assert abs(book.cash.iloc[0])<1e-6 and pd.isna(book.target.iloc[0])
    scale=book.pre.iloc[0]/native.iloc[0]
    alt_pos=pos*scale
    alt_cash=cash*scale
    reserve=0.
    records=[]; executed=[]
    for date,obs in book.iterrows():
        quotes=op.loc[date]
        # All active positions and trades have observed quotes here.
        day=orders[orders.date.eq(date)]
        needed=set(pos.index[pos.abs()>1e-9])|set(alt_pos.index[alt_pos.abs()>1e-9])|set(day.ticker)
        assert np.isfinite(quotes[list(needed)]).all()
        quotes=quotes.fillna(1.)
        baseline=pos.dot(quotes)+cash
        value=alt_pos.dot(quotes)+alt_cash
        np.testing.assert_allclose(baseline, native.at[date], atol=2e-6, rtol=0)
        regular=day[day.kind.eq('REBALANCE')]
        for r in regular.itertuples():
            pos[r.ticker]+=r.signed_notional_eur/quotes[r.ticker]
            cash-=r.signed_notional_eur+r.cost_eur
        if not regular.empty or pd.notna(obs.target):
            weights=pos*quotes/(pos.dot(quotes)+cash)
            weights=weights.where(weights.abs()>1e-10,0.)
            desired,alt_cash,reserve,fee,trades=allocate(value,alt_pos*quotes,weights,reserve,obs.target)
            alt_pos=desired/quotes
            executed.extend(dict(date=date,event='APERTURA',isin=t,signed_notional=v,fee=1+abs(v)*RATE)
                            for t,v in trades.items())
        for stop in day[day.kind.eq('STOP')].itertuples():
            t=stop.ticker
            fill=stops.at[(date,t),'fill_price']/mapping.at[t,'scale']
            np.testing.assert_allclose(pos[t]*fill,stop.notional_eur,atol=1e-6,rtol=0)
            pos[t]=0.;cash+=stop.notional_eur-stop.cost_eur
            notional=alt_pos[t]*fill
            if notional>1e-8:
                fee=1+RATE*notional
                alt_cash+=notional-fee
                executed.append(dict(date=date,event='STOP',isin=t,signed_notional=-notional,fee=fee))
            alt_pos[t]=0.
        assert alt_cash>=reserve-2e-7 and pos.min()>=-1e-7 and alt_pos.min()>=-1e-7
        records.append(dict(date=date,u44=baseline,sleeve=obs.pre,etf_replay=value,
                            cash_reserve=reserve,extra_target=obs.target))
    result=pd.DataFrame(records).set_index('date')
    save(result.reset_index(),prefix+'TR_VERIFICA_ETF.csv')
    save(pd.DataFrame(executed),prefix+'TR_ORDINI_VERIFICATI.csv')
    amounts=[]
    for name in result[['u44','sleeve','etf_replay']]:
        amounts.append(dict(account=name,**stats(result[name])))
    save(pd.DataFrame(amounts),prefix+'TR_RISCONTRO.csv')
    if pair:
        return
    pairs=read(HERE/'POSIZIONI_TR.csv',parse_dates=['start','end'])
    diag=[]
    for start,g in pairs.groupby('start'):
        names=list(g['isin'])
        # Use 63 most recent exchange sessions, with strictly consecutive observed closes.
        benchmark=frames['IE00B5BMR087'].index
        dates=benchmark[benchmark<start][-64:]
        changes=close[names].reindex(dates).pct_change(fill_method=None).iloc[1:].dropna()
        assert len(changes)>=50
        for row in g.itertuples():
            ret=op.at[row.end,row.isin]/op.at[start,row.isin]-1
            np.testing.assert_allclose(ret,row.gross_return,atol=1e-10)
        diag.append(dict(month=start,known=dates[-1],first=g.ticker.iloc[0],second=g.ticker.iloc[1],
                         paired_days=len(changes),correlation_before=changes.iloc[:,0].corr(changes.iloc[:,1])))
    save(pd.DataFrame(diag),'TR_CORRELAZIONI.csv')


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('olc108')
    cli.add_argument('--coppia',action='store_true')
    args=cli.parse_args()
    replay(args.olc108,args.coppia)
