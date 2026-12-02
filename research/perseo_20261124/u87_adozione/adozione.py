"""Attiva una singola politica di riserva sulla base di due conti ombra passati."""
from pathlib import Path
import sys
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parent
sys.path.insert(0,str(PROJECT/'u87_rientro'))
import rientro


def select(ref, monthly, rules):
    active = False
    last = 'piena'
    orders, rows = {},[]
    for date,(known,state) in sorted(rules.items()):
        if last == 'piena' and state!='piena':
            assert known < date and known in ref.index
            i = ref.index.searchsorted(known-pd.DateOffset(years=3),side='right')-1
            active = False
            gain = protection = np.nan
            start = pd.NaT
            if i>=0:
                start = ref.index[i]
                a,b = monthly.loc[start:known],ref.loc[start:known]
                gain = a.iat[-1]/a.iat[0]-b.iat[-1]/b.iat[0]
                protection = (a/a.cummax()-1).min()-(b/b.cummax()-1).min()
                active = gain>1e-12 and protection>1e-12
            rows.append(dict(date=date,known=known,window_start=start,return_diff=gain,maxdd_diff=protection,accepted=active))
        if active:
            orders[date] = known,state
        if state=='piena':
            active = False
        last = state
    return orders,pd.DataFrame(rows)


def run():
    prices, plans = rientro.read_inputs()
    report, signals,paths,fills = [],[],[],[]
    for market in rientro.riserva.MARKETS:
        frame = prices[prices.market==market].set_index('date').sort_index()
        p = plans[plans.market==market]
        src = frame[frame.bps==15]
        rule,_ = rientro.riserva.decisions(src.core,src.benchmark,'mensile',0)
        rules = {'U75':{},'mensile':rule}
        controls = rientro.books_for(src,p[p.bps==15],rules)
        ref,monthly = controls['U75'].nav,controls['mensile'].nav
        selected,records = select(ref,monthly,rule)
        border = pd.Timestamp('2024-06-14')
        small = src.loc[:border]
        short_rule,_ = rientro.riserva.decisions(small.core,small.benchmark,'mensile',0)
        short_books = rientro.books_for(small,p[(p.bps==15)&(p.date<=border)],{'U75':{},'mensile':short_rule})
        short,partial = select(short_books['U75'].nav,short_books['mensile'].nav,short_rule)
        pd.testing.assert_frame_equal(records[records.date<=border].reset_index(drop=True),partial)
        assert short=={d:v for d,v in selected.items() if d<=border}
        signals.append(records.assign(market=market))
        rules['adozione'] = selected
        for bps in [15,30]:
            for lag in [0,1]:
                books = rientro.books_for(frame[frame.bps==bps],p[p.bps==bps],rules,bps,lag)
                for method,b in books.items():
                    for window,start in [('intero',None),('dal_2023','2023-01-01')]:
                        s = rientro.riserva.stats(b.nav.loc[start:])
                        report.append(dict(market=market,bps=bps,lag=lag,method=method,window=window,**s))
                    if method=='adozione':
                        tags = dict(market=market,bps=bps,lag=lag)
                        paths.append(b[['nav','post','fee','target','target_benchmark']].reset_index().assign(**tags))
                        fills.append(b.loc[b.fee>0,['turn_u44','turn_benchmark','fee','known']].reset_index().assign(**tags))
    for f,name in [(pd.DataFrame(report),'SINTESI.csv'),(pd.concat(signals),'USCITE.csv'),
                   (pd.concat(paths),'NAV.csv.gz'),(pd.concat(fills),'ORDINI.csv')]:
        f.to_csv(HERE/name,index=False,float_format='%.14g',compression={'method':'gzip','mtime':0} if name.endswith('.gz') else None)


if __name__=='__main__':
    run()
