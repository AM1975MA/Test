"""Reconcile each ETF and fees during the control portfolio's worst drawdown."""
import argparse
import pickle
from pathlib import Path
import numpy as np
import pandas as pd
from market import MARKETS,OUT
from run import save


def run(work):
    orders=pd.read_csv(OUT/'ordini_standard.csv.gz',parse_dates=['date'])
    nav=pd.read_csv(OUT/'nav_giornaliero_standard.csv.gz',parse_dates=['date'])
    names_by_market=pd.read_csv(OUT/'episodi.csv',parse_dates=['peak','trough']).query("method=='CONTROLLO'").set_index('market')
    output=[]
    for market in MARKETS:
        with (work/(market+'all.pkl')).open('rb') as f:m,_,_=pickle.load(f)
        q=m.q
        names=pd.Index(q['tickers']);paths=nav[nav.market.eq(market)].set_index('date')
        start=names_by_market.at[market,'peak'];end=names_by_market.at[market,'trough']
        a=m.days.get_loc(start);b=m.days.get_loc(end)
        detail={}
        for rule in ('CONTROLLO','VOL_STOP'):
            trades=orders[orders.market.eq(market)&orders.method.eq(rule)]
            qty=np.zeros_like(q['O']);fills=np.zeros_like(qty);fees=0
            for r in trades.itertuples():
                k=m.days.get_loc(r.date);j=names.get_loc(r.ticker)
                qty[k,j]+=r.notional/r.price
                if a<=k<b:
                    fees+=r.fee
                    if r.kind=='STOP':
                        fills[k,j]+=(-r.notional/r.price)*(r.price-q['O'][k,j])
            mark=qty.cumsum(axis=0)[a:b]*(q['O'][a+1:b+1]-q['O'][a:b])
            contribution=pd.Series((mark+fills[a:b]).sum(axis=0),index=names)
            contribution.loc['COSTI']=-fees
            contribution/=paths.loc[start,rule]
            assert abs(contribution.sum()-(paths.loc[end,rule]/paths.loc[start,rule]-1))<2e-9
            detail[rule]=contribution
        tbl=pd.DataFrame(detail).rename_axis('ticker').reset_index()
        tbl['delta']=tbl.VOL_STOP-tbl.CONTROLLO
        output.append(tbl[tbl[['CONTROLLO','VOL_STOP']].abs().max(axis=1)>1e-10].assign(market=market,start=start,end=end))
    save(pd.concat(output),OUT/'attribuzione_drawdown.csv')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('work',type=Path)
    run(p.parse_args().work)
