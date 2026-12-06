"""Verifica su piani appaiati e bootstrap comune dei mesi, con esiti distinti dal conto."""
from pathlib import Path
import argparse
import numpy as np
import pandas as pd
from dati import MARKETS, save
from modelli import METHODS
from episodi import rotations


def block_intervals(groups,categories):
    keys=list(groups)
    periods=[d.date.dt.to_period('M') for d in groups.values()]
    months=pd.period_range(min(x.min() for x in periods),max(x.max() for x in periods),freq='M')
    rng=np.random.default_rng(20261206)
    starts=rng.integers(len(months),size=(12000,(len(months)+5)//6))
    ix=((starts[:,:,None]+np.arange(6))%len(months)).reshape(len(starts),-1)[:,:len(months)]
    rows=[];zs=[]
    for key in keys:
        d=groups[key]
        tally=d.groupby(d.date.dt.to_period('M')).delta.agg(['sum','count']).reindex(months,fill_value=0)
        denom=tally['count'].to_numpy()[ix].sum(axis=1)
        assert np.all(denom>0)
        bs=tally['sum'].to_numpy()[ix].sum(axis=1)/denom
        mean=d.delta.mean()
        se=bs.std(ddof=1)
        zs.append((bs-mean)/se if se>1e-14 else np.zeros(len(ix)))
        rows.append(dict(zip(categories,key))|dict(n=len(d),delta=mean,se=se))
    critical=np.quantile(np.abs(zs).max(axis=0),.95)
    result=pd.DataFrame(rows)
    result['low']=result.delta-critical*result.se
    result['high']=result.delta+critical*result.se
    return result


def performance(out,pred,methods=METHODS,suffix=''):
    p=pred[pred.formed].copy()
    p=p[p.groupby(['market','method','date']).spread.transform('count')==3]
    assert p.groupby(['market','method','date']).size().eq(3).all()
    uniform=p[p.method=='RANGO'].assign(method='META',p=.5)
    p=pd.concat([p,uniform],ignore_index=True)
    p['win']=p.spread.gt(0)
    p['brier']=(p.p-p.win.astype(float))**2
    p['logloss']=np.where(p.win,-np.log(p.p),-np.log1p(-p.p))
    p['bin']=pd.cut(p.p,[-.001,.4,.5,.6,1],right=False,labels=['meno40','40_50','50_60','oltre60'])
    calibration=p.groupby(['market','method','bin'],observed=True).agg(n=('p','size'),forecast=('p','mean'),observed=('win','mean')).reset_index()
    save(calibration,out/f'calibrazione{suffix}.csv')
    grouped=p.groupby(['market','method','date'])
    plans=grouped.agg(brier=('brier','mean'),logloss=('logloss','mean'),prob=('p','mean'),win=('win','mean')).reset_index()
    best=p.sort_values(['p','rank'],ascending=[False,True],kind='stable').drop_duplicates(['market','method','date']).copy()
    best['right']=best.win.astype(float)
    future=grouped.spread.max().rename('max').reset_index()
    best=best.merge(future,on=['market','method','date'])
    best['best3']=(best.spread==best['max']).astype(float)
    plans=plans.merge(best[['market','method','date','rank','ticker','right','best3','spread']],on=['market','method','date'])
    for metric,ref,label in [('brier','RANGO','brier'),('right','META','prima_scelta')]:
        pivot=plans.pivot(index=['market','date'],columns='method',values=metric)
        groups={}
        for m in MARKETS:
            by=pivot.loc[m]
            for rule in methods:
                if rule=='RANGO':continue
                groups[m,rule]=(by[rule]-by[ref]).rename('delta').reset_index()
        save(block_intervals(groups,['market','method']),out/f'intervalli_{label}{suffix}.csv')
    batches=[]
    for zone,g in [('valutabile',plans),('pre2024',plans[plans.date.dt.year<2024]),('dal2024',plans[plans.date.dt.year>=2024]),('senza2025',plans[plans.date.dt.year!=2025])]:
        v=g.groupby(['market','method']).agg(n=('date','size'),start=('date','min'),finish=('date','max'),
              brier=('brier','mean'),logloss=('logloss','mean'),forecast=('prob','mean'),observed=('win','mean'),
              hit_rate=('right','mean'),best_of_three=('best3','mean'),mean_spread=('spread','mean')).reset_index()
        v['skill']=1-v.brier/v.market.map(v[v.method=='RANGO'].set_index('market').brier)
        batches.append(v.assign(period=zone))
    save(pd.concat(batches),out/f'metriche_previsione{suffix}.csv')
    save(plans,out/f'previsione_per_piano{suffix}.csv.gz')


def economic(out,tag='sfida',methods=METHODS):
    monthly=[];stats=[];without=[]
    for m in MARKETS:
        s=pd.read_csv(out/f'conti_{tag}_{m}.csv.gz')
        stats.append(s)
        clock=rotations('selezione_regionale.csv',m).index
        navs=pd.read_csv(out/f'nav_{tag}_{m}.csv.gz',parse_dates=['date'])
        for (rule,fee,lag),g in navs.groupby(['method','bps','lag']):
            curve=g.set_index('date').nav.reindex(clock)
            assert len(curve)==83 and curve.notna().all()
            r=np.diff(np.log(curve))
            valid=clock[:-1].year!=2025
            year=np.diff(clock.to_numpy())[valid].sum()/np.timedelta64(1,'D')/365.2425
            tags=dict(market=m,method=rule,bps=fee,lag=lag)
            monthly.append(pd.DataFrame(dict(date=clock[:-1],end=clock[1:],log_net=r)).assign(**tags))
            without.append(dict(**tags,cagr=np.expm1(r[valid].sum()/year)))
    monthly=pd.concat(monthly)
    wide=monthly.query('bps==15 and lag==0').pivot(index=['market','date'],columns='method',values='log_net')
    groups={(m,rule):(wide.loc[m,rule]-wide.loc[m,'U109']).rename('delta').reset_index() for m in MARKETS for rule in methods}
    save(block_intervals(groups,['market','method']),out/f'intervalli_conto_{tag}.csv')
    save(pd.DataFrame(without),out/f'senza2025_{tag}.csv')
    save(pd.concat(stats),out/f'sintesi_conti_{tag}.csv')
    save(monthly,out/f'mensili_{tag}.csv.gz')


if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('out',type=Path);a.add_argument('part',choices=['previsione','conto','tutto'])
    p=a.parse_args()
    if p.part in ('previsione','tutto'):
        performance(p.out,pd.read_csv(p.out/'previsioni_full.csv.gz',parse_dates=['date']))
    if p.part in ('conto','tutto'):economic(p.out)
