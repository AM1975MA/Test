"""Reuse U76 execution, stops and costs. Apply as-of changes to both native and transferred scores."""
import argparse
from pathlib import Path
import sys
import pandas as pd
from pannelli import PROJECT, WORK
sys.path.insert(0,str(PROJECT/'u77'))
from conto import with_overlay
from studio import END
import engine
import run76
from verify76 import load_candidates,verify_buys,rebuild_account


def run(market,mode,scores,out,cache,until):
    def select(source_market):
        family=mode
        if mode.endswith('_LOCALE'):
            family=mode.removesuffix('_LOCALE') if source_market==market else 'BASE'
        return with_overlay(source_market,family,scores)
    engine.scores=select
    root=out/mode;run76.main(market,cache,root,until)
    folder=root/market;candidates=load_candidates(folder);checked=[]
    for bps in [15,30]:
        buys=verify_buys(folder,bps,candidates)
        checked.append(dict(market=market,mode=mode,bps=bps,buys=len(buys),
                        max_nav_error=rebuild_account(folder,market,bps,cache)))
        if bps==15 and mode=='ML42':
            buys.to_csv(folder/'GIUSTIFICAZIONI.csv.gz',index=False,float_format='%.12g',
                        compression={'method':'gzip','mtime':0})
    pd.DataFrame(checked).to_csv(folder/'CONTROLLO.csv',index=False)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('market',choices=['USA','EU','TR']);p.add_argument('mode',choices=['ML42','ML42_LOCALE','COMPACT125','COMPACT125_LOCALE','CLUSTER12','TECNICHE8'])
    p.add_argument('--until',type=pd.Timestamp,default=END);p.add_argument('--scores',type=Path,default=WORK/'full')
    p.add_argument('--cache',type=Path,default=Path('work76'));p.add_argument('--out',type=Path,default=WORK/'accounts')
    a=p.parse_args();run(a.market,a.mode,a.scores,a.out,a.cache,a.until)
