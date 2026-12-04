"""Exploratory loss-budget mechanism, fixed after the primary series was examined."""
import argparse
import pickle
from pathlib import Path
import numpy as np
import pandas as pd
from market import CUT,MARKETS,OUT,load_reentry
from run import CASES,DEV_END,metrics,save,simulate
from stop_rules import stop_distances,extended_engine


def setup(m,base):
    day=np.arange(len(m.days))
    fixed=np.maximum.accumulate(np.where(m.q['events'],day,0))
    dist=stop_distances(m)[fixed]
    size=.055/dist
    active=len(m.q['tickers'])-2
    adjusted=base.copy()
    adjusted[:,:active]*=size[:,:active]
    adjusted[:,active]+=base[:,:active].sum(axis=1)-adjusted[:,:active].sum(axis=1)
    np.testing.assert_allclose(adjusted.sum(axis=1),1)
    np.testing.assert_allclose(base[:,:active]*.055,adjusted[:,:active]*dist[:,:active],atol=2e-15)
    return dist,{'BUDGET_STOP':adjusted,'DISTANZA_MENSILE':base}


def run(work,root):
    module,_=load_reentry(root)
    engine=extended_engine(module)
    rows=[];paths=[];journals=[];monthly=[]
    for market in MARKETS:
        prefix={}
        for group,cases in [('dev',CASES[:2]),('all',CASES)]:
            with (work/(market+group+'.pkl')).open('rb') as f:m,tapes,_=pickle.load(f)
            m.distances,options=setup(m,tapes['CONTROLLO'])
            for (bps,lag,slip) in cases:
                for method,tape in options.items():
                    key=(method,bps,lag,slip)
                    equity,orders,audit=simulate(m,tape,'VOL_STOP',bps,lag,slip,module,engine)
                    if group=='dev':
                        prefix[key]=equity
                        continue
                    if key in prefix:
                        np.testing.assert_allclose(equity.loc[:DEV_END],prefix[key],rtol=0,atol=2e-7)
                    tags=dict(market=market,method=method,bps=bps,lag=lag,slip=slip)
                    ends=equity.loc[m.plans.index]
                    monthly.append(pd.DataFrame({'date':ends.index[:-1],'end':ends.index[1:],
                            'net':ends.values[1:]/ends.values[:-1]-1}).assign(**tags))
                    if (bps,lag,slip)==(15,0,0):
                        paths.append(equity.rename('nav').rename_axis('date').reset_index().assign(**tags))
                        journals.append(orders.assign(**tags))
                    for phase,series in [('dev',equity.loc[:DEV_END]),('confirm',equity.loc[CUT:]),('full',equity)]:
                        rows.append(dict(**tags,phase=phase,max_nav_error=audit['max_nav_error'],
                                         **metrics(series,orders,m.plans.index)))
    s=pd.DataFrame(rows)
    dims=['market','bps','lag','slip','phase']
    base=pd.read_csv(OUT/'confronti.csv').query("method=='CONTROLLO'")[dims+['cagr','maxdd']]
    s=s.merge(base,on=dims,suffixes=('','_base'))
    s['delta_cagr']=s.cagr-s.cagr_base
    s['delta_dd']=s.maxdd-s.maxdd_base
    save(s,OUT/'budget_confronti.csv')
    save(pd.concat(journals).drop(columns=['bps','lag','slip']),OUT/'budget_ordini.csv.gz')
    save(pd.concat(paths).pivot(index=['market','date'],columns='method',values='nav').reset_index(),OUT/'budget_nav.csv.gz')
    save(pd.concat(monthly).pivot(index=['market','bps','lag','slip','date','end'],columns='method',values='net').reset_index(),OUT/'budget_mensili.csv.gz')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('work',type=Path);p.add_argument('reentry',type=Path)
    a=p.parse_args()
    run(a.work,a.reentry)
