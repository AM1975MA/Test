"""Estrae e riconcilia il nastro U44/U47 a 15 pb dal replay originale (78 mesi)."""
import argparse
from pathlib import Path
import sys
from types import SimpleNamespace
import warnings
from zipfile import ZipFile

import numpy as np
import pandas as pd

HERE=Path(__file__).resolve().parent


def run(names):
    # Run from the prepared root containing u47_robustezza, review_src and inputs.
    sys.path.insert(0,str(Path('u47_robustezza').resolve()))
    import core47
    study=core47.Study()
    all_days=[]; all_lines=[]; all_orders=[]
    for market in names:
        cache = Path(f'baseline_{market}.npz')
        if not cache.exists():
            m,fit,activation,_ = study.market(market)
            recorder = core47.Recorder(m,fit,activation)
            reference,_,_ = study.run(m,core47.CASES[0],recorder,save=True)
            study.check(m,core47.CASES[0],reference['ledger'][:,0],False)
            np.savez_compressed(cache, dates=m.days.to_numpy(),names=np.asarray(m.ctx[0]['tickers'],dtype=str),tape=recorder.tape)
        with np.load(cache) as raw:
            dates=pd.DatetimeIndex(raw['dates']); recorded=raw['tape']; names_orig=raw['names']
        ctx=core47.new_context(study.previous,study.run27,study.stage,study.source,market)
        q, _, signal, corr, bm=ctx
        ids=np.asarray(q['tickers'], dtype=str)
        np.testing.assert_array_equal(ids,names_orig)
        control=core47.reentry.Controller('SHOCK_DEPTH',core47.reentry.Inputs(q,bm),0)
        observer=core47.FrozenCore(recorded)
        def execute(state,events,**kw):
            return study.engine(dict(state,_decision_observer=observer,_u47_overlay=None),events,**kw)
        _,book,_,stops,orders=study.replay.simulate(study.previous,execute,q,signal,corr,market,core47.CASES[0],control)
        study.replay.check_orders(q,book,orders,stops)
        study.check(SimpleNamespace(name=market,days=dates),core47.CASES[0],book['ledger'][:,0],False)
        if 'observed' in q:
            observed=q['observed']
        else:
            assert market=='USA'
            with ZipFile('inputs/PERSEO_U19_CODICE_RISULTATI.zip') as archive:
                member,=[n for n in archive.namelist() if n.endswith('/USA_OPEN.pkl')]
                raw_opens=pd.read_pickle(archive.open(member))
            observed=raw_opens.reindex(index=dates,columns=ids).gt(0).to_numpy()
        cash_ids=np.array(['CASH_' in ticker for ticker in ids])
        assert not cash_ids.any() or (np.ptp(q['O'][:,cash_ids],axis=0)<1e-12).all()
        bench={'USA':'SPY','EU':'SXR8.DE','TR':'IE00B5BMR087'}[market]
        col={t:i for i,t in enumerate(ids)}
        orders=pd.DataFrame(orders).assign(market=market)
        orders['date']=dates[orders['index']]; all_orders.append(orders)
        stop={(r['signal_index'],r['ticker']):r for r in stops}
        grouped={i:g for i,g in orders.groupby('index')}
        expected_nav=10000*book['ledger'][:,0]
        units=np.zeros(len(ids)); cash=10000.
        for k,day in enumerate(dates):
            price=q['O'][k]; pre=units.copy()
            np.testing.assert_allclose(units@price+cash,expected_nav[k], atol=2e-7,rtol=0)
            fees=0.;fills={}; regular=False
            traded=grouped.get(k, orders.iloc[:0]); trades=traded[traded.kind=='REBALANCE']
            for row in trades.itertuples():
                j=col[row.ticker]; assert not cash_ids[j]
                units[j]+=row.signed_notional_eur/price[j]
                cash-=row.signed_notional_eur+row.cost_eur; fees+=row.cost_eur; regular=True
            mid=units.copy(); val=expected_nav[k]-fees
            if k<len(dates)-1:
                # A no-order internal rebalance may occur while the whole parent is cash.
                regular=regular or bool(book['ledger'][k,3])
            for row in traded[traded.kind=='STOP'].itertuples():
                j=col[row.ticker]; rec=stop[k,row.ticker]; fill=rec['fill_price']
                qty=10000*rec['quantity']; np.testing.assert_allclose(qty*fill,-row.signed_notional_eur,atol=2e-7)
                units[j]-=qty; cash-=row.signed_notional_eur+row.cost_eur
                fills[j]=fill
            keep=(np.abs(mid*price)>1e-6)|(np.abs(pre*price)>1e-6)
            keep[col[bench]]=True
            if k<len(dates)-1:
                actual=10000*(book['primary_units'][k]+book['defensive_units'][k])
                np.testing.assert_allclose(units[~cash_ids]*price[~cash_ids],actual[~cash_ids]*price[~cash_ids],atol=2e-6,rtol=0)
                np.testing.assert_allclose(cash,10000*book['free_cash'][k]+actual[cash_ids]@price[cash_ids],atol=2e-6,rtol=0)
            all_days.append((market,day,expected_nav[k],regular,fees,cash))
            for j in np.flatnonzero(keep):
                all_lines.append((market,day,ids[j],price[j],observed[k,j],pre[j],mid[j]*price[j]/val,units[j],fills.get(j,np.nan)))
        print(market,len(dates),len(orders),len(stops),'validated',flush=True)
    frames=[(pd.DataFrame(all_days,columns='market date nav_u44 regular fee_open cash_post'.split()),'GIORNI'),
            (pd.DataFrame(all_lines,columns='market date ticker mark observed pre_units core_weight post_units stop_fill'.split()),'NASTRO'),
            (pd.concat(all_orders,ignore_index=True)[['market','date','kind','ticker','signed_notional_eur','cost_eur']],'ORDINI_U44')]
    for df,key in frames:
        df.to_csv(HERE/(key+'_STORIA.csv.gz'),index=False,float_format='%.16g',compression={'method':'gzip','mtime':0})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('markets',nargs='*',default=['TR','USA','EU']);args=p.parse_args()
    with warnings.catch_warnings():
        warnings.filterwarnings('ignore',category=RuntimeWarning);run(args.markets)
