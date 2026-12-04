"""Concentration diagnostic triggered by ex-post attribution, with both accounts treated equally."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from panel import PROJECT,OUT
from bars import metadata
from ledger94 import feed,summary
from study import CUT,DEVEND,save
from nativo import regional,weight_signal,build_tapes,simulate,CASES

def run(cache,inputs):
    op,cl=feed('EU',cache,inputs)
    cal=pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date','known']).query("market=='EU'").set_index('date')
    shortlist=pd.read_csv(cache/'EU_rosa_decisioni.csv.gz',parse_dates=['date']).query("method=='ROSA_SECONDA'").set_index('date')
    sectors=metadata('EU').gruppo
    module,engine=regional.load_reentry(inputs)
    us=regional.macro(inputs,cache)
    results=[]
    for rule in ['CONTROLLO','ROSA_SECONDA']:
        plans=cal.copy()
        if rule=='ROSA_SECONDA':
            plans[['a','b']]=shortlist.loc[plans.index,['a','b']]
            for day,r in plans.iterrows():
                if (r.a,r.b)!=(cal.at[day,'a'],cal.at[day,'b']):
                    plans.at[day,'quota_a_se_coppia']=weight_signal(op,cl,day,[r.a,r.b])[0]
        pack=regional.prepare('EU',cache,us,plans=plans)
        assert pack.reserve.target.eq(1).all()
        tapes,_=build_tapes(pack)
        w=tapes['CONTROLLO'].copy()
        banks=np.isin(pack.q['tickers'],sectors[sectors.eq('BANCHE')].index)
        w[:,-2]+=w[:,banks].sum(axis=1)
        w[:,banks]=0.
        assert np.allclose(w.sum(axis=1),1)
        for bps,lag,slip in CASES:
            nav,orders,_=simulate(pack,w,'CONTROLLO',bps,lag,slip,module,engine)
            assert not orders.ticker.isin(sectors[sectors.eq('BANCHE')].index).any()
            for phase,series in [('dev',nav.loc[:DEVEND]),('full',nav),('confirm',nav.loc[CUT:])]:
                results.append(dict(method=rule,bps=bps,lag=lag,slip=slip,phase=phase,**summary(series,orders)))
    save(pd.DataFrame(results),OUT/'stress_banche.csv')

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('cache',type=Path);a.add_argument('inputs',type=Path)
    p=a.parse_args();run(p.cache,p.inputs)
