"""Diagnostic: same 10,000 account size on the first opening of January 2024."""
import argparse
import pickle
from pathlib import Path
import numpy as np
import pandas as pd
from market import CUT,MARKETS,OUT,load_reentry
from policy import METHODS
from run import metrics,simulate,save
from stop_rules import STOP_METHODS,extended_engine,stop_distances


def run(work,root):
    module,_=load_reentry(root)
    engine=extended_engine(module)
    rows=[]
    for market in MARKETS:
        with (work/(market+'all.pkl')).open('rb') as f:m,tapes,_=pickle.load(f)
        m.distances=stop_distances(m)
        for method in (*METHODS,*STOP_METHODS):
            nav,orders,audit=simulate(m,tapes.get(method,tapes['CONTROLLO']),method,15,0,0,module,engine,reset=True)
            window=nav.loc[CUT:]
            assert np.isclose(window.iloc[0],10000.)
            rows.append(dict(market=market,method=method,max_nav_error=audit['max_nav_error'],
                             **metrics(window,orders,m.plans.index)))
    s=pd.DataFrame(rows)
    base=s[s.method=='CONTROLLO'][['market','cagr','maxdd']]
    s=s.merge(base,on='market',suffixes=('','_base'))
    s['delta_cagr']=s.cagr-s.cagr_base
    s['delta_dd']=s.maxdd-s.maxdd_base
    save(s,OUT/'conferma_capitale_comune.csv')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path);p.add_argument('reentry',type=Path)
    a=p.parse_args()
    run(a.work,a.reentry)
