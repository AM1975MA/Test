"""Apply point-in-time Kalman or control forecasts to the complete U76 accounts."""
import argparse
from pathlib import Path
from filtri import HERE, MODES, MARKETS, END
import pandas as pd
from conto import with_overlay
import engine
import run76
from verify76 import verify_buys,load_candidates,rebuild_account


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('market',choices=MARKETS)
    parser.add_argument('mode',choices=(*MODES,'DLM','DLM_STATICO'))
    parser.add_argument('--until',type=pd.Timestamp,default=END)
    parser.add_argument('--scores',type=Path,default=Path('work80/full'))
    parser.add_argument('--out',type=Path,default=Path('work80/accounts'))
    args=parser.parse_args()
    engine.scores=lambda source:with_overlay(source,args.mode,args.scores)
    cache=Path('work76')
    root=args.out/args.mode
    run76.main(args.market,cache,root,args.until)
    folder=root/args.market
    candidates=load_candidates(folder)
    checked=[]
    for fee in (15,30):
        buys=verify_buys(folder,fee,candidates)
        checked.append(dict(market=args.market,mode=args.mode,bps=fee,buys=len(buys),
                            max_nav_error=rebuild_account(folder,args.market,fee,cache)))
        if args.mode=='K_RANGO' and fee==15:
            run76.write(buys,folder/'GIUSTIFICAZIONI.csv.gz')
    run76.write(pd.DataFrame(checked),folder/'CONTROLLO.csv')
