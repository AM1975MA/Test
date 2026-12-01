"""Replay leader choices inside U76, preserving each selected parent and its US transfers."""
import argparse
from pathlib import Path
import pandas as pd
from segnali import ARMS, MARKETS, PARENTS, END, parent_scores, save
import engine
import run76
from verify76 import load_candidates,verify_buys,rebuild_account

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=MARKETS)
    p.add_argument('parent',choices=PARENTS)
    p.add_argument('arm',choices=('GENITORE','GREZZO','INERZIA','FISSO_PARI','TARATO','TARATO_ATTIVO',*ARMS))
    p.add_argument('scope',choices=('GLOBALE','LOCALE','SOLO_USA'))
    p.add_argument('--until',type=pd.Timestamp,default=END)
    p.add_argument('--scores',type=Path,default=Path('work81/full'))
    p.add_argument('--out',type=Path,default=Path('work81/accounts'))
    a=p.parse_args()
    def effective(source):
        base=parent_scores(source,a.parent,a.until)
        if (a.scope=='LOCALE' and source!=a.market) or (a.scope=='SOLO_USA' and source!='USA'):
            return base
        path=a.scores/a.parent/source/'PUNTEGGI.csv.gz'
        panel=pd.read_csv(path,parse_dates=['day','signal'],float_precision='round_trip')
        changed=panel[(panel['mode']==a.arm)&(panel.native!=panel.applied)]
        assert not changed.duplicated(['signal','ticker']).any()
        for row in changed.itertuples():
            assert row.signal<row.day<=a.until and base.at[row.signal,row.ticker]==row.native
            base.at[row.signal,row.ticker]=row.applied
        return base
    engine.scores=effective
    root=a.out/a.parent/a.scope/a.arm;cache=Path('work76')
    run76.main(a.market,cache,root,a.until)
    folder=root/a.market;candidates=load_candidates(folder)
    checked=[]
    for fee in (15,30):
        buys=verify_buys(folder,fee,candidates)
        checked.append(dict(market=a.market,parent=a.parent,arm=a.arm,scope=a.scope,bps=fee,
                            buys=len(buys),max_nav_error=rebuild_account(folder,a.market,fee,cache)))
        if fee==15 and a.arm=='AVVERSO':
            save(buys,folder/'GIUSTIFICAZIONI.csv.gz')
    save(pd.DataFrame(checked),folder/'CONTROLLO.csv')
