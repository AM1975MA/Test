"""Replay sulle stesse aperture, coppie, riserve, costi e stop del controllo nativo."""
import argparse
import os
from pathlib import Path
import pickle
import sys
import numpy as np
import pandas as pd
from segnali import construct, outcomes, METHODS

HERE = Path(__file__).resolve().parent
PROJECT = Path(os.environ.get('PERSEO_PROJECT',HERE.parent)).resolve()
WORK = Path(os.environ['PERSEO_WORK']).resolve()
sys.path.insert(0,str(PROJECT/'u109'))
import prova
from prova import simulate, metrics, market, rotations

CASES = ((15,0),(30,0),(15,1))


def save(data, path):
    data.to_csv(path, index=False, float_format='%.15g',
                compression={'method':'gzip','mtime':0} if path.suffix=='.gz' else None)


def run(name, inputs, output):
    output.mkdir(exist_ok=True,parents=True)
    label = 'INTRAMESE' if name=='TR' else 'SOSTITUTO'
    def archived(stem):
        data = pd.read_csv(PROJECT/f'u109/risultati/{stem}_{name}.csv.gz',parse_dates=['date'])
        return data[data.method.eq(label)]
    official = archived('nav')
    ref_orders = archived('ordini')
    clock = rotations('selezione_regionale.csv',name).index
    module,engine = market.load_reentry(inputs)
    navs, orders, stats, checks = [],[],[],[]
    stored = {}
    for span in ('full','prefix'):
        with (WORK/f'{name}_{span}.pkl').open('rb') as src:
            m,base = pickle.load(src)
        tapes,signals = construct(m,base)
        if span=='full':
            full_signals=signals
            save(outcomes(m,signals).reset_index(),output/f'segnali_{name}.csv.gz')
        else:
            pd.testing.assert_frame_equal(signals,full_signals.loc[:signals.index[-1]])
        for fee,lag in CASES:
            for method in METHODS:
                tape=tapes[method]
                nav,trades,audit=simulate(m,tape,'CONTROLLO',fee,lag,0,module,engine)
                key=method,fee,lag
                tags=dict(market=name,method=method,bps=fee,lag=lag)
                if span=='prefix':
                    big,done=stored[key]
                    prefix_err=float((big.reindex(nav.index)-nav).abs().max())
                    assert prefix_err<2e-6
                    pd.testing.assert_frame_equal(trades,done[done.date<nav.index[-1]].reset_index(drop=True),atol=2e-6,rtol=1e-10)
                    checks.append(dict(**tags,span=span,ledger_err=audit['max_nav_error'],prefix_err=prefix_err))
                    continue
                stored[key]=nav,trades
                err=np.nan
                if method=='U109':
                    ref=official.query('bps==@fee and lag==@lag').set_index('date').nav
                    assert nav.index.equals(ref.index)
                    err=float((nav-ref).abs().max())
                    assert err<2e-6
                    if (fee,lag)==(15,0):
                        pd.testing.assert_frame_equal(trades,ref_orders[trades.columns].reset_index(drop=True),atol=2e-6,rtol=1e-10)
                checks.append(dict(**tags,span=span,ledger_err=audit['max_nav_error'],ref_err=err))
                navs.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
                orders.append(trades.assign(**tags))
                cut=clock[clock.year==2024][0]
                for phase,sub in [('full',nav),('pre2024',nav.loc[:cut]),('dal2024',nav.loc[cut:])]:
                    stats.append(dict(**tags,phase=phase,**metrics(sub,trades,clock)))
    for stem,frame in [('nav',pd.concat(navs)),('ordini',pd.concat(orders)),('conti',pd.DataFrame(stats)),('verifiche',pd.DataFrame(checks))]:
        save(frame,output/f'{stem}_{name}.csv.gz')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('market',choices=market.MARKETS)
    p.add_argument('inputs',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    run(args.market,args.inputs,args.output)
