"""Re-run the primary filter only on local EUR scores, holding US leaders fixed."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from filtri import build, scores, END, save
from conto import with_overlay
import engine
import run76
from verify76 import load_candidates,verify_buys,rebuild_account

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=['EU','TR'])
    p.add_argument('--parent',choices=['U76','COMPACT125'],default='U76')
    a=p.parse_args()
    base=lambda m: scores(m) if a.parent=='U76' else with_overlay(m,'COMPACT125',Path('work78/full'))
    local=base(a.market).copy()
    output=Path('work80/attribution')/a.parent/a.market
    output.mkdir(parents=True,exist_ok=True)
    records,diag=build(a.market,END,local)
    applied=records[records['mode']=='K_RANGO']
    for row in applied.itertuples():
        assert local.at[row.signal,row.ticker]==row.native and row.signal<row.day
        local.at[row.signal,row.ticker]=row.applied
    save(applied,output/'PUNTEGGI_LOCALI.csv.gz')
    engine.scores=lambda m:local if m==a.market else base(m)
    run76.main(a.market,Path('work76'),output.parent)
    candidates=load_candidates(output)
    rows=[]
    for b in (15,30):
        buys=verify_buys(output,b,candidates)
        rows.append(dict(market=a.market,parent=a.parent,bps=b,buys=len(buys),
                         max_nav_error=rebuild_account(output,a.market,b,Path('work76'))))
    save(pd.DataFrame(rows),output/'VERIFICA.csv')
