"""Verifica dei risultati da ricchezza giornaliera e rendimenti mensili salvati."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from conti_comuni import START,END,CHECK,JULY,HERE,write,metric


def check(out):
    nav=pd.read_csv(out/'NAV.csv.gz',parse_dates=['date'])
    returns=pd.read_csv(out/'MESI.csv',parse_dates=['start','end'])
    raw=pd.read_csv(out/'SINTESI.csv').set_index(['market','model'])
    checks=[];segments=[]
    for market,g in nav.groupby('market'):
        equity=g.pivot(index='date',columns='model',values='pre').sort_index()
        for model in equity:
            series=equity[model].dropna();ref=equity.U44.dropna()
            mu=raw.loc[(market,model)]
            monthly=returns[(returns.market==market)&(returns.model==model)].sort_values('start').copy()
            assert len(monthly)==82 and monthly.start.iloc[0]==START and monthly.end.iloc[-1]==END
            np.testing.assert_array_equal(monthly.end.values[:-1],monthly.start.values[1:])
            mult=np.prod(1+monthly.net)
            np.testing.assert_allclose(mult,series.iloc[-1]/series.iloc[0],rtol=3e-10)
            max_dd=np.min(series.values/np.maximum.accumulate(series.values))-1
            np.testing.assert_allclose([mu.maxdd,mu.cagr],[max_dd,np.expm1(np.log(mult)*365.25/(END-START).days)],atol=1.e-10)
            for tag,left,right in [('2020_2023',START,CHECK),('2024_2026',CHECK,END),('COMPLETO',START,END)]:
                n=series.loc[left:right];u=ref.loc[left:right]
                calc=metric(n);refstats=metric(u)
                segments.append(dict(market=market,model=model,segment=tag,**calc,cagr_U44=refstats['cagr'],dd_U44=refstats['maxdd']))
            base=returns[(returns.market==market)&(returns.model=='U44')].sort_values('start')
            delta=monthly.net.values-base.net.values
            checks.append(dict(market=market,model=model,months=len(monthly),sessions=len(series),
                 same_daily_calendar_U44=series.index.equals(ref.index),earliest=series.index[0],latest=series.index[-1],
                 beats_U44_months=(delta>1e-10).sum(),trails_U44_months=(delta< -1e-10).sum(),
                 flat_U44_months=(np.abs(delta)<=1e-10).sum()))
    assert len(raw)==15
    write(pd.DataFrame(checks),out/'VERIFICA.csv');write(pd.DataFrame(segments),out/'SOTTOPERIODI.csv')


if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('--out',type=Path,default=HERE);check(cli.parse_args().out)
