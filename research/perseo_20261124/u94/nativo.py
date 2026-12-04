"""Pass the frozen shortlist pairs to the historical risk engine and test native parity."""
import argparse
from pathlib import Path
import sys
import numpy as np
import pandas as pd

from panel import BM,OUT,PROJECT
from ledger94 import feed
from study import save,summary,CUT,DEVEND,FIRST,LAST

sys.path.insert(0,str(PROJECT/'u93'))
import market as regional
from policy import build_tapes
from run import simulate,CASES
sys.path.insert(0,str(PROJECT/'u91'))
from applica import weight_signal


def run(market,cache,inputs):
    op,cl=feed(market,cache,inputs)
    q0=pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv',parse_dates=['date','known']).query('market==@market').set_index('date')
    test=pd.read_csv(cache/f'{market}_rosa_decisioni.csv.gz',parse_dates=['date'])
    test=pd.concat([test,pd.read_csv(cache/f'{market}_a_fisso.csv',parse_dates=['date'])])
    baseline=pd.read_csv(PROJECT/'u93/results/nav_giornaliero_standard.csv.gz',parse_dates=['date']).query('market==@market').set_index('date').CONTROLLO
    module,engine=regional.load_reentry(inputs)
    us=regional.macro(inputs,cache)
    stats=[];allpaths=[];allorders=[];checks=[];extensions=[]
    for rule in ['CONTROLLO','ROSA_RANGO','ROSA_SECONDA','U91_A_FISSO']:
        plans=q0.copy()
        if rule!='CONTROLLO':
            alt=test[test.method==rule].set_index('date').reindex(plans.index)
            assert alt.a.isna().equals(alt.b.isna())
            plans[['a','b']]=alt[['a','b']]
            for day,r in alt.iterrows():
                if pd.notna(r.a) and (r.a,r.b)!=(q0.at[day,'a'],q0.at[day,'b']):
                    plans.at[day,'quota_a_se_coppia']=weight_signal(op,cl,day,[r.a,r.b])[0]
        pack=regional.prepare(market,cache,us,plans=plans)
        assert pack.reserve.target.eq(1).all()
        tapes,_=build_tapes(pack)
        for bps,lag,slip in CASES:
            nav,orders,audit=simulate(pack,tapes['CONTROLLO'],'CONTROLLO',bps,lag,slip,module,engine)
            if rule=='CONTROLLO' and (bps,lag,slip)==(15,0,0):
                np.testing.assert_allclose(nav,baseline,rtol=2e-10,atol=2e-6)
            if (bps,lag,slip)==(15,0,0):
                short=regional.prepare(market,cache,us,end=pd.Timestamp('2024-06-14'),plans=plans)
                local_tapes,_=build_tapes(short)
                truncated,_,_=simulate(short,local_tapes['CONTROLLO'],'CONTROLLO',bps,lag,slip,module,engine)
                err=float((nav.loc[truncated.index]-truncated).abs().max())
                assert err<2e-6
                checks.append(dict(market=market,method=rule,days=len(truncated),max_nav_error=err))
                extra=regional.prepare(market,cache,us,end=pd.Timestamp('2026-11-12'),plans=plans)
                ex_tapes,_=build_tapes(extra)
                post,_,_=simulate(extra,ex_tapes['CONTROLLO'],'CONTROLLO',bps,lag,slip,module,engine)
                np.testing.assert_allclose(post.loc[nav.index],nav,rtol=0,atol=2e-6)
                index=BM[market];end=post.index[-1]
                extensions.append(dict(market=market,method=rule,start=LAST,end=end,sessions=len(post.loc[LAST:])-1,
                    net=post.loc[end]/post.loc[LAST]-1,bm_open_return=op.loc[end,index]/op.loc[LAST,index]-1))
            tags=dict(market=market,method=rule,bps=bps,lag=lag,slip=slip)
            for phase,series in [('dev',nav.loc[:DEVEND]),('full',nav),('confirm',nav.loc[CUT:])]:
                stats.append(dict(**tags,phase=phase,**summary(series,orders),max_ledger_error=audit['max_nav_error']))
            allpaths.append(nav.rename('nav').rename_axis('date').reset_index().assign(**tags))
            if (bps,lag,slip)==(15,0,0):
                allorders.append(orders.assign(**tags))
    for label,table in [('prefix',pd.DataFrame(checks)),('novembre',pd.DataFrame(extensions)),('conti',pd.DataFrame(stats)),('nav',pd.concat(allpaths)),('ordini',pd.concat(allorders))]:
        save(table,cache/f'{market}_nativo_{label}.csv.gz')


if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('market',choices=BM);a.add_argument('cache',type=Path);a.add_argument('inputs',type=Path)
    p=a.parse_args();run(p.market,p.cache,p.inputs)
