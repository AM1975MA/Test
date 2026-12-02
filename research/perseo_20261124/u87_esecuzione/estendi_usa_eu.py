"""Recupera gli eseguiti U44/U56 fra luglio e novembre con le decisioni archiviate."""
import argparse
from pathlib import Path
import sys
import tempfile
from unittest.mock import patch
import warnings
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
START, END = pd.Timestamp('2026-07-01'),pd.Timestamp('2026-11-13')


def europe(study,inputs):
    sys.path[:0] = [str(PROJECT/'u55'),str(PROJECT/'u56')]
    import run55
    import replay56
    import forward
    quotes = pd.read_csv(inputs/'PERSEO_U56_OHLC_20261102_20261126.csv',parse_dates=['date'],float_precision='round_trip')
    quotes = {t:g.set_index('date').sort_index() for t,g in quotes.groupby('ticker')}
    old_prices = forward.price_bridge
    old_risk = forward.bridge_risk
    extended_risk = replay56.risk_with_extension(old_risk)
    audit = []
    macro = None

    def append_prices(old,market,bars,overlap):
        q, qa = old_prices(old,market,bars,overlap)
        if market=='EU':
            q = replay56.extend_eu(q,quotes,audit,bars)
        return q,qa

    def append_risk(old,q,market,ddfirst,v6,usa):
        nonlocal macro
        if market!='EU':
            return old_risk(old,q,market,ddfirst,v6,usa)
        macro = replay56.extend_macro(usa,quotes,audit)
        return extended_risk(old,q,market,ddfirst,v6,macro)

    with tempfile.TemporaryDirectory() as tmp, ZipFile(inputs/'PERSEO_U19_CODICE_RISULTATI.zip') as archive:
        port, = [n for n in archive.namelist() if n.endswith('/V6_PORT_SOURCE.py')]
        path = Path(archive.extract(port,tmp))
        def finish(q,v6):
            replay56.finish_v6(q,macro,v6,path)
        extra = pd.read_csv(PROJECT/'u55/results/SCORES_LOCAL_EU.csv',parse_dates=['signal_date'],float_precision='round_trip')
        hist = pd.concat([study.local,extra.loc[extra.signal_date>=START,study.local.columns]])
        with patch.multiple(forward,price_bridge=append_prices,bridge_risk=append_risk):
            market,_,_,_ = run55.market_tail(study,inputs,extra,hist,end=replay56.END,finish_state=finish)
    return market.ctx


def contexts(market,study,inputs):
    import core47
    import review_selection
    import veto
    if market=='USA':
        review_selection.INPUT = inputs
        q = review_selection.load_tape(study.previous)
        days = pd.DatetimeIndex(q['dates'])
        ctx = review_selection.context(study.previous,q,days)
        ranking = veto.official_scores(q,days,np.flatnonzero(q['events']))
        features = veto.DecisionInputs(q,ranking,ctx[-1])
        table = pd.read_csv(Path('review_src/u44_veto/results/AZIONI.csv'),parse_dates=['date']).query('cost==15 and phase=="POST_LUGLIO" and model=="RICCO"').set_index('date')
        def choose(event,day):
            if day not in table.index:
                return None
            row = table.loc[day]
            assert features.names[event.donor]==row.original
            match, = [v for v in event.options if v.name==row.action and features.names[v.index]==row.ticker]
            return match
        live = veto.LiveVeto(features,choose,lambda k: days[k] in table.index)
    else:
        ctx = europe(study,inputs)
        table = pd.read_csv(PROJECT/'u56/results/VETO_U44.csv').query('bps==15')
        assert table.empty
        live = None
    with np.load(f'baseline_{market}.npz') as raw:
        historical = raw['tape']
        np.testing.assert_array_equal(raw['names'],np.asarray(ctx[0]['tickers']))
        np.testing.assert_array_equal(raw['dates'],ctx[1][:len(historical)].to_numpy())

    class Policy:
        def before(self,k,target,held):
            if ctx[1][k]<START:
                return historical[k].copy()
            return live.before(k,target,held) if live else target

    q,dates,signal,corr,benchmark = ctx
    control = core47.reentry.Controller('SHOCK_DEPTH',core47.reentry.Inputs(q,benchmark),0)
    observer = Policy()
    def execute(state,events,**kw):
        return study.engine(dict(state,_decision_observer=observer,_u47_overlay=None),events,**kw)
    _,book,_,stops,orders = study.replay.simulate(study.previous,execute,q,signal,corr,market,core47.CASES[0],control)
    study.replay.check_orders(q,book,orders,stops)
    if live:
        assert len(live.logs)==len(table)
        # U44 published its post-June phase with its veto disabled during the
        # historical warm-up. Verify this source separately from the continuous book.
        live.active = None
        live.logs.clear()
        source_control = core47.reentry.Controller('SHOCK_DEPTH',core47.reentry.Inputs(q,benchmark),0)
        def original_phase(state,events,**kw):
            return study.engine(dict(state,_decision_observer=live,_u47_overlay=None),events,**kw)
        _,original,_,_,_ = study.replay.simulate(study.previous,original_phase,q,signal,corr,market,core47.CASES[0],source_control)
        ref = pd.read_csv(Path('review_src/u44_veto/results/NAV.csv'),parse_dates=['date']).query('cost==15 and phase=="POST_LUGLIO" and model=="RICCO"').set_index('date').nav
        orig = pd.Series(original['ledger'][:,0],index=dates).loc[ref.index]
        np.testing.assert_allclose(orig/orig.iat[0],ref,rtol=2e-12)

    return q,dates,book,stops,orders


def export(market,study,inputs):
    q,dates,book,stops,orders = contexts(market,study,inputs)
    official = pd.read_csv(PROJECT/f'u75/NAV_{market}.csv.gz',parse_dates=['date']).query('method=="U44"').set_index('date').nav
    series = pd.Series(10000*book['ledger'][:,0],index=dates).reindex(official.index)
    assert series.notna().all()
    np.testing.assert_allclose(series.loc[:START],official.loc[:START],rtol=2e-10)
    if market=='EU':
        np.testing.assert_allclose(series,official,rtol=2e-10)
    delta = (series-official).abs()
    pd.DataFrame([dict(market=market,dates=len(series),max_abs=delta.max(),max_relative=(delta/official).max(),
                       end_native=series.iat[-1],end_aggregate=official.iat[-1])]).to_csv(
                           HERE/f'RACCORDO_{market}.csv',index=False,float_format='%.16g')
    names = np.asarray(q['tickers'],dtype=str)
    cash = np.char.find(names,'CASH_')>=0
    bench = {'EU':'SXR8.DE','USA':'SPY'}[market]
    records,lines = [],[]
    first,last = dates.get_loc(START),dates.get_loc(END)
    fills = {(s['signal_index'],s['ticker']):s['fill_price'] for s in stops}
    trades = pd.DataFrame(orders)
    trades = trades[(trades['index']>=first)&(trades['index']<last)].copy()
    trades['date'] = dates[trades['index']]
    traded = {k:g for k,g in trades.groupby('index')}
    for k in range(first,last+1):
        day = dates[k]
        nav = 10000*book['ledger'][k,0]
        pre = 10000*(book['primary_units'][k-1]+book['defensive_units'][k-1])
        pre[cash] = 0.
        px, mid = q['O'][k],pre.copy()
        regular = k<last and bool(book['ledger'][k,3])
        fees=0.
        if k in traded:
            rotations = traded[k].query('kind=="REBALANCE"')
            regular = regular or len(rotations)>0
            for row in rotations.itertuples():
                j = np.flatnonzero(names==row.ticker).item()
                mid[j] += row.signed_notional_eur/px[j]
                fees += row.cost_eur
        keep = (abs(pre*px)>1e-6)|(abs(mid*px)>1e-6)|(names==bench)
        records.append(dict(market=market,date=day,nav_u44=nav,regular=regular))
        for j in np.flatnonzero(keep):
            lines.append(dict(market=market,date=day,ticker=names[j],mark=px[j],observed=q['observed'][k,j],
                              core_weight=mid[j]*px[j]/(nav-fees),stop_fill=fills.get((k,names[j]),np.nan) if k<last else np.nan))
    for f,name in [(pd.DataFrame(records),'GIORNI'),(pd.DataFrame(lines),'NASTRO'),(trades.assign(market=market)[['market','date','kind','ticker','signed_notional_eur','cost_eur']],'ORDINI_U44')]:
        f.to_csv(HERE/f'{name}_CODA_{market}.csv.gz',index=False,float_format='%.16g',compression={'method':'gzip','mtime':0})
    print(market,len(records),len(trades),'ordini riconciliati',flush=True)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('markets',nargs='*',default=['USA','EU'])
    parser.add_argument('--inputs',type=Path,default=Path('inputs'))
    args = parser.parse_args()
    warnings.filterwarnings('ignore',category=RuntimeWarning)
    warnings.filterwarnings('ignore',category=FutureWarning)
    sys.path.insert(0,str(Path('u47_robustezza').resolve()))
    from core47 import Study
    study = Study()
    for market in args.markets:
        export(market,study,args.inputs.resolve())
