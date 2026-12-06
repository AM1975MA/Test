"""Verifica di estensione sugli otto giorni di dati condivisi oltre il termine primario."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from prova import OUT,build,market,build_tapes,simulate,save


def run(name,cache,inputs):
    end=pd.Timestamp('2026-11-12')
    plan,_,_=build(name,cache,inputs,end)
    us=market.macro(inputs,cache)
    mod,eng=market.load_reentry(inputs)
    published=pd.read_csv(OUT/f'nav_{name}.csv.gz',parse_dates=['date']).query('bps==15 and lag==0')
    info=[]
    for rule,p in plan.items():
        pack=market.prepare(name,cache,us,end=end,plans=p)
        assert pack.reserve.target.eq(1).all()
        tapes,_=build_tapes(pack)
        nav,_,_=simulate(pack,tapes['CONTROLLO'],'CONTROLLO',15,0,0,mod,eng)
        ref=published[published.method==rule].set_index('date').nav
        np.testing.assert_allclose(nav.loc[ref.index],ref,rtol=0,atol=2e-6)
        tail=nav.loc[market.LAST:]
        info.append(dict(market=name,method=rule,start=tail.index[0],end=tail.index[-1],sessions=len(tail)-1,
                         net=tail.iloc[-1]/tail.iloc[0]-1))
    save(pd.DataFrame(info),OUT/f'estensione_{name}.csv')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('market',choices=market.MARKETS)
    a.add_argument('cache',type=Path);a.add_argument('inputs',type=Path)
    p=a.parse_args();run(p.market,p.cache,p.inputs)
