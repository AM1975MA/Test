"""Confronti appaiati, episodi di scelta e intervalli simultanei sullo stesso calendario."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from replay import market, rotations, save

METHODS=('TREND','RISCHIO','RV21','COMBINATA','SETTORI','DIRETTO')
N_BOOT=12_000


def block_indices(n,length,rng):
    starts=rng.integers(n,size=(N_BOOT,(n+length-1)//length))
    return ((starts[:,:,None]+np.arange(length))%n).reshape(N_BOOT,-1)[:,:n]


def simultaneous(matrix,labels):
    rng=np.random.default_rng(20261206)
    samples=matrix[block_indices(len(matrix),6,rng)].mean(axis=1)
    estimate=matrix.mean(axis=0)
    se=samples.std(axis=0,ddof=1)
    z=np.divide(samples-estimate,se,out=np.zeros_like(samples),where=se>1e-14)
    cutoff=np.quantile(abs(z).max(axis=1),.95)
    return pd.DataFrame([dict(market=k[0],method=k[1],mean_log=x,low=x-cutoff*s,high=x+cutoff*s,
                              blocks=6,months=len(matrix),replicates=N_BOOT,critical=cutoff)
                         for k,x,s in zip(labels,estimate,se)])


def slope_diagnostics(out,m):
    raw=pd.read_csv(out/f'segnali_{m}.csv.gz')
    w=raw.dropna(subset=['rv_next5'])
    dl=np.log(w.har/w.rv21)+w.rv_next5*(1/w.har-1/w.rv21)
    ix=block_indices(len(w),6,np.random.default_rng(284))
    lo,hi=np.quantile(dl.to_numpy()[ix].mean(axis=1),[.025,.975])
    h=raw.dropna(subset=['score','ra','rb']).copy()
    h['change']=(h.trend_weight-h.weight).abs()>1e-8
    changed=h[h.change].copy()
    ra,rb=changed.ra,changed.rb
    changed['gross_pair_log_adv']=np.log1p(changed.trend_weight*ra+(1-changed.trend_weight)*rb)-np.log1p(changed.weight*ra+(1-changed.weight)*rb)
    changed['market']=m
    save(changed,out/f'episodi_trend_{m}.csv')
    paired=raw.dropna(subset=['ra','rb','weight','plan_end']).copy()
    best=np.where(paired.ra>paired.rb,2/3,1/3)
    r_best=best*paired.ra+(1-best)*paired.rb
    r_base=paired.weight*paired.ra+(1-paired.weight)*paired.rb
    # Native 50/50 fallback is also allowed to stay unchanged.
    oracle=np.maximum(0,np.log1p(r_best)-np.log1p(r_base))
    years=(pd.to_datetime(paired.plan_end)-pd.to_datetime(paired.date)).dt.days.sum()/365.2425
    return dict(market=m,paired_intervals=len(paired),paired_years=years,
                pure_sleeve_oracle_annual_log=oracle.sum()/years,weeks=len(w),ql_diff=dl.mean(),ql_low=lo,ql_high=hi,
                risk_review=len(raw),risk_fit=raw.har.notna().sum(),
                evaluated_trend=len(h),changed=len(changed),wins=(changed.gross_pair_log_adv>0).sum(),
                mean_change=changed.gross_pair_log_adv.mean(),
                direction_acc=np.mean(np.sign(h.score)==np.sign(h.ra-h.rb)),
                score_rho=spearmanr(h.score,h.ra-h.rb).statistic)


def sector_diagnostics(out,m):
    fc=pd.read_csv(out/f'previsioni_settori_{m}.csv.gz')
    choices=pd.read_csv(out/f'cambi_settori_{m}.csv.gz')
    records=[]
    for rule in ('SETTORI','DIRETTO'):
        corr=[]
        for date,g in fc.groupby('date'):
            valid=g.dropna(subset=[rule,'ret'])
            if len(valid)>=8 and valid[rule].nunique()>1:
                corr.append(spearmanr(valid[rule],valid.ret).statistic)
        s=choices[choices.method.eq(rule)]
        changed=s[s.final!=s.old]
        lookup=fc.set_index(['date','ticker']).ret.to_dict()
        spread=np.array([lookup.get((r.date,r.final),np.nan)-lookup.get((r.date,r.old),np.nan) for r in changed.itertuples()])
        spread=spread[np.isfinite(spread)]
        up=spread[spread>0].mean() if (spread>0).any() else np.nan
        down=-spread[spread<=0].mean() if (spread<=0).any() else np.nan
        records.append(dict(market=m,method=rule,dates_ic=len(corr),mean_rank_ic=np.mean(corr),
                            mean_win=up,mean_loss=down,break_even_rate=down/(up+down),
                            proposals=(s.proposed!=s.old).sum(),changes=len(changed),observed=len(spread),
                            better=(spread>0).sum(),mean_spread=spread.mean() if len(spread) else np.nan))
    return records


def run(out):
    monthly=[];stats=[];without=[];attributions=[];risk=[];sector=[]
    for m in market.MARKETS:
        def read(stem):
            return pd.concat([pd.read_csv(out/f'{stem}_{suffix}{m}.csv.gz',parse_dates=['date'] if stem=='nav' else None)
                              for suffix in ('','settori_')],ignore_index=True)
        nav=read('nav')
        stats.append(read('conti'))
        clock=rotations('selezione_regionale.csv',m).index
        risk.append(slope_diagnostics(out,m))
        sector+=sector_diagnostics(out,m)
        for (fee,lag),g in nav.groupby(['bps','lag']):
            daily=g.pivot(index='date',columns='method',values='nav').sort_index()
            x=daily.reindex(clock)
            assert x.notna().all().all() and len(x)==83
            months=np.log(x).diff().iloc[1:].set_axis(clock[:-1])
            months.index.name='date'
            monthly.append(months.reset_index().melt(id_vars='date',var_name='method',value_name='log_net')
                           .assign(market=m,bps=fee,lag=lag))
            take=clock[:-1].year!=2025
            years=np.diff(clock.to_numpy())[take].sum()/np.timedelta64(1,'D')/365.2425
            for method,r in months.items():
                without.append(dict(market=m,method=method,bps=fee,lag=lag,months=take.sum(),
                                    years=years,cagr=np.expm1(r[take].sum()/years)))
            if (fee,lag)==(15,0):
                r=np.log(daily).diff().dropna()
                for method in METHODS:
                    saved=(r[method].clip(upper=0)-r.U109.clip(upper=0)).sum()
                    gained=(r[method].clip(lower=0)-r.U109.clip(lower=0)).sum()
                    np.testing.assert_allclose(saved+gained,np.log(daily[method].iloc[-1]/daily.U109.iloc[-1]),atol=1e-12)
                    attributions.append(dict(market=m,method=method,negative_days_contribution=saved,
                                             positive_days_contribution=gained,total_log=saved+gained))
    months=pd.concat(monthly)
    select=months.query('bps==15 and lag==0').copy()
    select['month']=select.date.dt.to_period('M')
    wide=select.pivot(index='month',columns=['market','method'],values='log_net')
    keys=[(m,r) for m in market.MARKETS for r in METHODS]
    matrix=np.stack([wide[k]-wide[k[0],'U109'] for k in keys],axis=1)
    assert matrix.shape==(82,18) and np.isfinite(matrix).all()
    primary=[i for i,k in enumerate(keys) if k[1] not in ('SETTORI','DIRETTO')]
    concentration=[]
    for j,(m,rule) in enumerate(keys):
        d=pd.Series(matrix[:,j],index=wide.index)
        target_month=(np.log(1.30)-np.log(1+pd.concat(stats).query("market==@m and method=='U109' and phase=='full' and bps==15 and lag==0").cagr.iloc[0]))/12
        concentration.append(dict(market=m,method=rule,best_month=str(d.idxmax()),net_log=d.sum(),
                                  total_ex_best=d.sum()-d.max(),top_month=d.max(),needed_monthly_log_30pct=target_month))
    for file,data in [('concentrazione.csv',pd.DataFrame(concentration)),('mensili.csv.gz',months),('sintesi.csv',pd.concat(stats)),('senza_2025.csv',pd.DataFrame(without)),
                     ('incertezza_18.csv',simultaneous(matrix,keys)),('incertezza_12.csv',simultaneous(matrix[:,primary],[keys[i] for i in primary])),
                     ('diagnosi_trend_rischio.csv',pd.DataFrame(risk)),('diagnosi_settori.csv',pd.DataFrame(sector)),
                     ('attribuzione.csv',pd.DataFrame(attributions))]:
        save(data,out/file)


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('results',type=Path)
    run(p.parse_args().results)
