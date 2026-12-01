"""Inject only precomputed as-of local scores and run the complete original U76 account."""
import argparse
from pathlib import Path
import sys
import pandas as pd
import numpy as np
from studio import HERE, END
import engine
import run76
from selection import scores as native_scores
from verify76 import verify_buys, load_candidates, rebuild_account


def with_overlay(market,mode,from_dir):
    base=native_scores(market).copy()
    if mode=='BASE' or (mode in ('FLOW','FLOW21') and market!='TR'):
        return base
    panel=pd.read_csv(from_dir/market/'PUNTEGGI.csv.gz',parse_dates=['signal','day'],float_precision='round_trip')
    rows=panel[(panel['mode']==mode)&(panel.applied!=panel.native)]
    assert (rows.signal<rows.day).all() and not rows.duplicated(['signal','ticker']).any()
    for r in rows.itertuples():
        assert abs(base.at[r.signal,r.ticker]-r.native)<1e-14
        base.at[r.signal,r.ticker]=r.applied
    return base


def run():
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=['USA','EU','TR']);p.add_argument('mode',choices=['BASE','SESSION','RESIDUAL','JOINT','JOINT_LOCALE','FLOW','FLOW21'])
    p.add_argument('--scores',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    p.add_argument('--cache',type=Path,default=Path('work76'));p.add_argument('--until',type=pd.Timestamp,default=END)
    a=p.parse_args()
    # The account and native veto are both rebuilt under the altered scores, including USA leaders for EUR.
    def effective_scores(market):
        if a.mode=='JOINT_LOCALE':
            return with_overlay(market,'JOINT' if market==a.market else 'BASE',a.scores)
        return with_overlay(market,a.mode,a.scores)
    engine.scores=effective_scores
    root=a.out/a.mode
    run76.main(a.market,a.cache,root,a.until)
    path=root/a.market
    candidates=load_candidates(path);checks=[]
    for bps in [15,30]:
        details=verify_buys(path,bps,candidates)
        if bps==15:
            details.to_csv(path/'GIUSTIFICAZIONI.csv.gz',index=False,float_format='%.12g',
                           compression={'method':'gzip','mtime':0})
        checks.append(dict(market=a.market,mode=a.mode,bps=bps,buys=len(details),
                           max_nav_error=rebuild_account(path,a.market,bps,a.cache)))
    pd.DataFrame(checks).to_csv(path/'CONTROLLO.csv',index=False)


if __name__=='__main__':run()
