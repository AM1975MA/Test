"""Reconcile P&L for each ETF in the published, geographically legal European portfolios."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from panel import OUT
from ledger94 import feed
from study import FIRST,LAST,CUT,DEVEND,save

def run(cache,inputs):
    op,cl=feed('EU',cache,inputs)
    marks=op.fillna(cl.ffill().shift())
    nav=pd.read_csv(cache/'EU_nativo_nav.csv.gz',parse_dates=['date']).query('bps==15 and lag==0 and slip==0').pivot(index='date',columns='method',values='nav')
    orders=pd.read_csv(cache/'EU_nativo_ordini.csv.gz',parse_dates=['date'])
    tables=[]
    for phase,start,end in [('dev',FIRST,DEVEND),('full',FIRST,LAST),('confirm',CUT,LAST)]:
        pnl={}
        for rule,o in orders.groupby('method'):
            unit=o.notional/o.price
            def marked(day):
                idx=o.date<day
                q=unit[idx].groupby(o.loc[idx,'ticker']).sum()
                q=q[q.abs()>1e-8]
                assert marks.loc[day,q.index].notna().all()
                return q*marks.loc[day,q.index]
            flow=o[(o.date>=start)&(o.date<end)]
            am=marked(end).subtract(marked(start),fill_value=0).subtract(flow.groupby('ticker').notional.sum(),fill_value=0)
            am.loc['COSTI']=-flow.fee.sum()
            assert abs(am.sum()-(nav.at[end,rule]-nav.at[start,rule]))<3e-5
            pnl[rule]=am/nav.at[start,rule]
        t=pd.DataFrame(pnl).fillna(0)
        t['delta_vs_u93']=t.ROSA_SECONDA-t.CONTROLLO
        tables.append(t.rename_axis('ticker').reset_index().assign(phase=phase))
    save(pd.concat(tables),OUT/'attribuzione_rosa_eu.csv')

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('inputs',type=Path)
    p=a.parse_args();run(p.cache,p.inputs)
