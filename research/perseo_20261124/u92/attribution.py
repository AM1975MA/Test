"""Where the fresh signal changes a pair; paired net-month contributions."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from bars import MARKETS
from retrain import OUT,CUT
from evidence import decisions


def run(cache):
    orders=decisions()
    monthly=pd.read_csv(OUT/'rendimenti_mensili.csv.gz',parse_dates=['date']).query("period=='confirm' and bps==15 and lag==0")
    rows=[]; tails=[]
    for market in MARKETS:
        frame=pd.read_pickle(cache/(market+'.pkl'))
        frame=frame[frame.monthly&frame.date.ge(CUT)&frame.y.notna()]
        base=orders.query("market==@market and model=='base' and date>=@CUT and end==end").set_index('date')
        cand=orders.query("market==@market and model=='distinto' and date>=@CUT and end==end").set_index('date')
        net=monthly[monthly.market.eq(market)].pivot(index='date',columns='model',values='net')
        for d in base.index:
            a,b=base.loc[d],cand.loc[d]
            changed={a.a,a.b}!={b.a,b.b}
            row=dict(market=market,date=d,old_a=a.a,old_b=a.b,new_a=b.a,new_b=b.b,changed=changed,
                     delta_base=net.at[d,'distinto']-net.at[d,'base'],delta_U91=net.at[d,'distinto']-net.at[d,'U91'])
            rows.append(row)
            g=frame[frame.date.eq(d)].set_index('ticker')
            for label,pair in [('distinto',b),('base',a)]:
                y=g.y_rank.reindex([pair.a,pair.b]).dropna()
                if len(y):
                    tails.append(dict(market=market,model=label,date=d,bottom_decile=np.mean(y<=.1),mean_percentile=np.mean(y)))
    x=pd.DataFrame(rows)
    x.to_csv(OUT/'attribuzione_mensile.csv',index=False)
    pd.DataFrame(tails).groupby(['market','model']).agg(bottom_decile=('bottom_decile','mean'),
            mean_percentile=('mean_percentile','mean'),months=('date','size')).reset_index().to_csv(OUT/'code_coppia.csv',index=False)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cache',type=Path)
    run(parser.parse_args().cache)
