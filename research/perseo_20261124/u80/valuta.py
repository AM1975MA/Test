"""Paired forecasting, execution and prefix tests for the predeclared U80 experiments."""
import argparse
from pathlib import Path
import sys
import numpy as np
import pandas as pd
from filtri import HERE, MARKETS, MODES, save
from dinamico import DISCOUNTS
from studio import scorecard
from verify76 import check_prefix
from sintesi import account_summary
sys.path.insert(0,str(HERE.parent/'u78'))
from risultati import make_zip

WORK=Path('work80')
OUT=HERE/'results'
CUTS=('2023-06-15','2026-10-15')
ALL=(*MODES,*DISCOUNTS)


def read(path):
    return pd.read_csv(path,float_precision='round_trip')


def by_market(market):
    full=pd.concat([read(WORK/source/market/'PUNTEGGI.csv.gz') for source in ('full','dlm')])
    with np.load(Path('work76')/f'{market}_quotes.npz') as data:
        op=pd.DataFrame(data['O'],index=pd.DatetimeIndex(data['dates']),columns=data['names'])
    days=sorted(full.day.unique())
    next_day=dict(zip(days,days[1:]))
    rows=[]
    for mode,g in full.groupby('mode'):
        prior_old=prior_new=prior_leaders=None
        for day,h in g.groupby('day'):
            raw=h.native.to_numpy(); applied=h.applied.to_numpy(); names=h.ticker.to_numpy()
            old=names[np.argsort(-raw)[:2]];new=names[np.argsort(-applied)[:2]]
            complete=day in next_day
            y=(op.loc[next_day[day],names]/op.loc[day,names]-1).to_numpy() if complete else np.full(len(h),np.nan)
            comparable=len(h)==10 and np.isfinite(y).all()
            leaders=set(names[np.argsort(-y)[:2]]) if comparable else None
            emerging=leaders-prior_leaders if leaders is not None and prior_leaders is not None else set()
            stats=scorecard(raw,applied,y)
            if not comparable:
                stats['top1_base']=stats['top1_new']=stats['top2_base']=stats['top2_new']=np.nan
            r=dict(market=market,mode=mode,day=day,signal=h.signal.iloc[0],ready=h.ready.iloc[0],complete=complete,
                   comparable=comparable,changed=set(new)!=set(old),native='|'.join(old),selection='|'.join(new),
                   reallocated_base=len(set(old)-prior_old)/2 if prior_old is not None else np.nan,
                   reallocated_new=len(set(new)-prior_new)/2 if prior_new is not None else np.nan,
                   emerging_count=len(emerging),emerging_base=len(emerging&set(old)),emerging_new=len(emerging&set(new)),
                   **stats)
            rows.append(r);prior_old=set(old);prior_new=set(new);prior_leaders=leaders
    return pd.DataFrame(rows)


def indices(n):
    rng=np.random.default_rng(8001)
    starts=rng.integers(0,n,(10000,(n+5)//6))
    return ((starts[:,:,None]+np.arange(6))%n).reshape(10000,-1)[:,:n]


def ranking(months):
    rows=[]
    for (m,v),g in months.groupby(['market','mode']):
        s=g[g.complete]
        row=dict(market=m,mode=v,closed=len(s),ready=int(s.ready.sum()),
                 top2_months=int(s.top2_new.notna().sum()),changed=int(s.changed.sum()))
        for key in ('ic','top1','top2','pair','reallocated'):
            for tag in ('base','new'):
                row[key+'_'+tag]=s[key+'_'+tag].mean()
        for tag in ('base','new'):
            row['new_leader_'+tag]=s['emerging_'+tag].sum()/s.emerging_count.sum()
        rows.append(row)
    data=months[months.complete & months['mode'].eq('K_RANGO')].copy()
    data['period']=pd.to_datetime(data.day).dt.to_period('M')
    data['delta']=data.top2_new-data.top2_base
    x=data.pivot(index='period',columns='market',values='delta')
    samp=np.nanmean(x.to_numpy()[indices(len(x))],axis=1)
    se=np.std(samp,axis=0,ddof=1);point=x.mean().to_numpy()
    crit=np.quantile(np.max(np.abs((samp-point)/se),axis=1),.95)
    simultaneous=pd.DataFrame(dict(market=x.columns,months=x.count().to_numpy(),delta=point,
                                    low=point-crit*se,high=point+crit*se))
    return pd.DataFrame(rows),simultaneous


def forecast_prefix(market):
    rows=[]
    for cut in CUTS:
        for folder,shortdir in [('full',cut),('dlm','dlm_'+cut)]:
            for filename in ['PUNTEGGI.csv.gz','PARAMETRI.csv']:
                a=read(WORK/folder/market/filename)
                b=read(WORK/shortdir/market/filename)
                time='day' if 'day' in a else 'signal'
                pd.testing.assert_frame_equal(a[a[time]<=cut].reset_index(drop=True),b,
                                              check_exact=False,atol=2e-12,rtol=2e-12)
                rows.append(dict(market=market,cut=cut,test=folder+'_'+filename,rows=len(b)))
    return rows


def economic_pairs():
    from run76 import measure
    rows=[]
    refs=[('K_RANGO','U76'),('K_RANGO','EMA_RANGO'),('K_PREZZO','MOM_GREZZO'),
          ('DLM','DLM_STATICO'),('DLM','U76'),('K_PREZZO','U76')]
    for market in MARKETS:
        for fee in (15,30):
            navs={}
            for mode in ('U76','COMPACT125',*ALL):
                if mode=='U76':
                    folder=HERE.parent/'u76/results'/market
                elif mode=='COMPACT125':
                    folder=Path('work78/accounts')/mode/market
                else:
                    folder=WORK/'accounts'/mode/market
                v=read(folder/'NAV.csv.gz').query("method=='U76' and bps==@fee")
                navs[mode]=v.set_index(pd.to_datetime(v.date)).nav
            pairs=refs+([(v,'COMPACT125') for v in ('K_RANGO','K_PREZZO','DLM')] if market=='TR' else [])
            for method,baseline in pairs:
                a,b=navs[method],navs[baseline]
                assert a.index.equals(b.index)
                t=list(a.groupby(a.index.to_period('M')).head(1).index)+[a.index[-1]]
                x=np.diff(np.log(a.loc[t]));y=np.diff(np.log(b.loc[t]))
                factor=365.25/(t[-1]-t[0]).days
                samples=indices(len(x))
                boot=np.expm1(x[samples].sum(1)*factor)-np.expm1(y[samples].sum(1)*factor)
                lo,hi=np.quantile(boot,[.025,.975])
                delta=x-y
                rows.append(dict(market=market,bps=fee,method=method,reference=baseline,
                                 cagr=measure(a)['cagr'],base_cagr=measure(b)['cagr'],
                                 delta_cagr=measure(a)['cagr']-measure(b)['cagr'],low=lo,high=hi,
                                 without_best=np.expm1((x.sum()-delta.max())*factor)-np.expm1(y.sum()*factor),
                                 positive_months_10bps=(delta>.001).sum(),negative_months_10bps=(delta<-.001).sum()))
    return pd.DataFrame(rows)


def main(forecasts_only=False):
    OUT.mkdir(exist_ok=True)
    months=pd.concat([by_market(m) for m in MARKETS],ignore_index=True)
    assert len(months)==83*3*len(ALL)
    scores,intervals=ranking(months)
    save(months,OUT/'FORECAST_MENSILI.csv.gz')
    save(scores,OUT/'RANKING.csv');save(intervals,OUT/'INTERVALLI_PRIMARI.csv')
    checks=[row for m in MARKETS for row in forecast_prefix(m)]
    if forecasts_only:
        return
    summary,effects,orders=account_summary(WORK/'accounts')
    expected={(m,k,b) for m in MARKETS for k in ALL for b in (15,30)}
    assert len(orders)==len(expected) and set(orders[['market','mode','bps']].itertuples(index=False,name=None))==expected
    save(summary,OUT/'CONTI.csv');save(effects,OUT/'ATTRIBUZIONE.csv.gz');save(orders,OUT/'VERIFICA_ACQUISTI.csv')
    save(economic_pairs(),OUT/'CONFRONTI_APPAIATI.csv')
    for m in MARKETS:
        for cut in CUTS:
            n,o=check_prefix(WORK/'accounts/K_RANGO'/m,WORK/'prefix'/cut/'K_RANGO'/m,cut)
            checks.append(dict(market=m,cut=cut,test='conto_K_RANGO_NAV',rows=n))
            checks.append(dict(market=m,cut=cut,test='conto_K_RANGO_ordini',rows=o))
        files={}
        for src in ('full','dlm'):
            for f in (WORK/src/m).iterdir():
                files[src+'/'+f.name]=f
        for mode in ALL:
            for fn in ('ORDINI.csv.gz','NAV.csv.gz','PIANI_15.csv','PIANI_30.csv','FIT.csv','CONTROLLO.csv'):
                files[mode+'/'+fn]=WORK/'accounts'/mode/m/fn
        files['K_RANGO/GIUSTIFICAZIONI.csv.gz']=WORK/'accounts/K_RANGO'/m/'GIUSTIFICAZIONI.csv.gz'
        make_zip(OUT/f'EVIDENZE_{m}.zip',files)
    save(pd.DataFrame(checks),OUT/'CONTROLLI_TEMPORALI.csv')


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--forecasts-only',action='store_true')
    main(p.parse_args().forecasts_only)
