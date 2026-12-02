"""Verifica indipendente delle quantità, della liquidità e delle aperture del conto."""
import numpy as np
import pandas as pd

from storia import HERE, instrument_tape, read, write


def run():
    nav, trades = read('NAV_STORIA.csv.gz'), read('ORDINI_STORIA.csv.gz')
    checks = []
    for market in nav.market.unique():
        days,names,marks,observed,_,fills,_ = instrument_tape(market)
        for method,b in nav[nav.market==market].groupby('method'):
            b=b.set_index('date').reindex(days.index)
            orders=trades[(trades.market==market)&(trades.method==method)]
            qty=np.zeros(len(names))
            cash=10000.
            grouped={d:g for d,g in orders.groupby('date')}
            max_nav=max_cash=0.
            for i,day in enumerate(days.index):
                held=np.abs(qty)>1e-8
                assert np.isfinite(marks[i,held]).all()
                opening=cash+qty[held]@marks[i,held]
                max_nav=max(max_nav,abs(opening-b.nav.iat[i]))
                if day in grouped:
                    for tx in grouped[day].itertuples():
                        k=names.get_loc(tx.ticker)
                        px=(fills if tx.kind=='STOP' else marks)[i,k]
                        assert tx.opening_observed and observed[i,k] and np.isclose(px,tx.price,rtol=1e-13)
                        assert abs(tx.fee-(1+0.0015*abs(tx.signed_notional)))<1e-9
                        qty[k]+=tx.signed_notional/px
                        cash-=tx.signed_notional+tx.fee
                max_cash=max(max_cash,abs(cash-b.cash_post.iat[i]))
                assert qty.min()>-1e-7
            assert max(max_nav,max_cash)<3e-5
            checks.append(dict(market=market,method=method,openings=len(b),orders=len(orders),max_abs_nav=max_nav,max_abs_cash=max_cash))
    write(pd.DataFrame(checks),'VERIFICA_CONTI.csv')


if __name__=='__main__':
    run()
