"""Reconcile prefix, opportunities, benchmark and simultaneous intervals."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from market import MARKETS, OUT, PROJECT
from run import DEV_END, PAIR, save
from stop_rules import STOP_METHODS

KEY=['market','method','bps','lag','slip']
DATES=['market','bps','lag','slip','date']
RNG_SEED=931204


def read(work,name,stage,market):
    return pd.read_csv(work/f'{name}_{stage}_{market}.csv.gz')


def prefix(work,market):
    rows=[]
    for group in ('dev','devstop'):
        for data in ('nav','ordini','segnali'):
            a=read(work,data,group,market)
            b=read(work,data,'all',market)
            if data=='segnali':
                b=b[b.date<='2023-12-01']
            else:
                b=b[b.method.isin(a.method.unique()) & b.bps.isin(a.bps.unique()) & (b.lag==0)&(b.slip==0)]
                b=b[b.date < '2023-12-01'] if data=='ordini' else b[b.date<='2023-12-01']
            keys=[x for x in [*KEY,'date','ticker','kind'] if x in a]
            a=a.sort_values(keys).reset_index(drop=True);b=b.sort_values(keys).reset_index(drop=True)
            pd.testing.assert_frame_equal(a,b,check_exact=False,rtol=3e-11,atol=2e-7)
            rows.append(dict(market=market,stage=group,table=data,rows=len(a),
                             max_error=(abs(a.nav-b.nav).max() if data=='nav' else np.nan)))
    return rows


def intervals(monthly):
    base=monthly[(monthly.bps==15)&(monthly.lag==0)&(monthly.slip==0)].copy()
    base['month']=base.date.str.slice(0,7)
    values=base.pivot(index='month',columns=['market','method'],values='net')
    keys=[key for key in values if key[1] not in ('CONTROLLO',PAIR)]
    diff=pd.DataFrame({key:values[key]-values[key[0],'CONTROLLO'] for key in keys})
    rows=[]
    for phase,x in [('dev',diff.loc[:'2023-11']),('confirm',diff.loc['2024-01':]),('full',diff)]:
        n=len(x);block=6
        rng=np.random.default_rng(RNG_SEED)
        starts=rng.integers(n,size=(6000,(n+block-1)//block))
        sample=((starts[:,:,None]+np.arange(block))%n).reshape(len(starts),-1)[:,:n]
        a=x.to_numpy()
        assert np.isfinite(a).all() and len(keys)==27
        avg=a.mean(axis=0);draw=a[sample].mean(axis=1)
        se=draw.std(axis=0,ddof=1)
        scores=np.divide(draw-avg,se,out=np.zeros_like(draw),where=se>1e-14)
        q=np.quantile(np.abs(scores).max(axis=1),.95)
        for j,(market,method) in enumerate(keys):
            rows.append(dict(market=market,method=method,phase=phase,months=n,mean_delta=avg[j],
                lo=avg[j]-q*se[j],hi=avg[j]+q*se[j],positive=(a[:,j]>1e-10).sum(),
                negative=(a[:,j]<-1e-10).sum(),simultaneous_critical=q))
    return pd.DataFrame(rows)


def run(work):
    groups={key:pd.concat([read(work,key,'all',m) for m in MARKETS],ignore_index=True)
            for key in ['metriche','mensili','ordini','audit','segnali','nav']}
    checks=[row for m in MARKETS for row in prefix(work,m)]
    save(pd.DataFrame(checks),OUT/'prefisso.csv')
    s=groups['metriche']
    dims=['market','bps','lag','slip','phase']
    base=s[s.method=='CONTROLLO'][[*dims,'cagr','maxdd','orders','stops']]
    s=s.merge(base,on=dims,suffixes=('','_base'),validate='many_to_one')
    s['delta_cagr']=s.cagr-s.cagr_base
    s['delta_dd']=s.maxdd-s.maxdd_base
    assert (s.groupby('phase').months.unique().map(list).to_dict()=={'confirm':[34],'dev':[47],'full':[82]})
    save(s,OUT/'confronti.csv')
    save(groups['audit'],OUT/'audit.csv')
    save(groups['segnali'],OUT/'segnali.csv.gz')
    save(intervals(groups['mensili']),OUT/'intervalli.csv')
    orders=groups['ordini']
    cat=pd.read_csv(PROJECT/'u91/risultati/panieri_attivi.csv.gz')
    for market in MARKETS:
        buy=orders[(orders.market==market)&(orders.notional>0)]
        assert set(buy.ticker)<=set(cat.loc[cat.market==market,'ticker'])
    save(orders.drop(columns=['bps','lag','slip']),OUT/'ordini_standard.csv.gz')
    # Market NAV around every opening for standard execution, full monthly paths across stresses.
    standard=groups['nav'].query('bps==15 and lag==0 and slip==0')
    save(standard.pivot(index=['market','date'],columns='method',values='nav').reset_index(),OUT/'nav_giornaliero_standard.csv.gz')
    save(groups['mensili'].pivot(index=[*DATES,'end'],columns='method',values='net').reset_index(),OUT/'rendimenti_mensili.csv.gz')
    u92=pd.read_csv(PROJECT/'u92/results/conti.csv').query("model=='U91'")
    native=s[s.method.isin(['CONTROLLO',PAIR]) & s.phase.isin(['full','confirm']) & s.slip.eq(0)]
    comparison=native.merge(u92,left_on=['market','phase','bps','lag'],right_on=['market','period','bps','lag'],suffixes=('','_u92'))
    save(comparison[['market','phase','method','bps','lag','cagr','maxdd','cagr_u92','maxdd_u92']],OUT/'ponte_u92.csv')
    # One row per completed cycle with the ETF choices shared by all methods.
    plans=pd.read_csv(PROJECT/'u91/risultati/selezione_regionale.csv').sort_values(['market','date'])
    plans['end']=plans.groupby('market').date.shift(-1)
    save(plans[plans.end.notna()][['market','date','end','known','a','b','quota_a_se_coppia']],OUT/'coppie.csv')
    assert all(map(lambda n:n==82,plans.dropna(subset=['end']).groupby('market').size()))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('work',type=Path)
    run(p.parse_args().work)
